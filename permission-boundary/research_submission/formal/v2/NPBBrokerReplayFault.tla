------------------------- MODULE NPBBrokerReplayFault ------------------------
(* Intentional negative control: ReplayCommit removes the PENDING-state guard.
   It is not a claim about the implementation. TLC must find a violation of
   AtMostOneEffectPerGrant under NPBBrokerReplayFaultMC.cfg. *)
EXTENDS NPBBroker

ReplayCommit(c) ==
    \E t \in Tokens:
        /\ c \in Clients /\ attemptToken[c] = t
        /\ attemptFP[c] = Fingerprint(t)
        /\ IdentityMatches(c, t)
        /\ gState[t] = "COMMITTED"
        /\ now < gExpiry[t]
        /\ effectCount' = [effectCount EXCEPT ![t] = @ + 1]
        /\ attemptToken' = [attemptToken EXCEPT ![c] = NoToken]
        /\ attemptFP' = [attemptFP EXCEPT ![c] = <<>>]
        /\ reply' = [reply EXCEPT ![c] = "AWAITING_DELIVERY"]
        /\ UNCHANGED <<now, gState, gPrincipal, gInstance, gProfile, gRequest,
                        gAction, gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest,
                        reviewedToken, reviewedFP>>

NextFault == Next \/ (\E c \in Clients: ReplayCommit(c))
SpecFault == Init /\ [][NextFault]_Vars

=============================================================================
