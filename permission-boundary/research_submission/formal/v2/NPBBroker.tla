----------------------------- MODULE NPBBroker -----------------------------
(*
  Bounded abstraction of npb_core.broker.TicketBroker.  A token identifies an
  already host-validated ticket; it is not an authority to submit new fields.
  The model is deliberately finite for TLC.  See FORMAL_VERIFICATION_REPORT.md
  for the implementation refinement mapping and omitted environment details.
*)
EXTENDS Naturals, FiniteSets, TLC

CONSTANTS Principals, Instances, Profiles, Requests, Tickets, Tokens, Clients,
          Alice, Bob, I1, I2, P1, P2, CreateTicket,
          NoToken, NoTicket, NoRequest, NoPrincipal, NoInstance, NoProfile,
          NoAction, NoTime, TimeBound

GrantStates == {"UNUSED", "PENDING", "COMMITTED", "EXPIRED"}
Replies == {"NONE", "REVIEWED", "AWAITING_DELIVERY", "CREATED", "BLOCKED", "UNKNOWN"}

(* The bounded policy is an abstraction of SupportService's host checks. *)
Authorized(p, i, ph, action, ticket) ==
    \/ /\ p = Alice /\ i = I1 /\ ph = P1 /\ action = CreateTicket /\ ticket \in Tickets
    \/ /\ p = Bob   /\ i = I2 /\ ph = P2 /\ action = CreateTicket /\ ticket \in Tickets

ClientPrincipal(c) == IF c \in {"c1", "c2"} THEN Alice ELSE Bob
ClientInstance(c) == IF c \in {"c1", "c2"} THEN I1 ELSE I2
ClientProfile(c) == IF c \in {"c1", "c2"} THEN P1 ELSE P2

VARIABLES now, gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
          gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
          reviewedToken, reviewedFP, attemptToken, attemptFP, reply

Vars == <<now, gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
          gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
          reviewedToken, reviewedFP, attemptToken, attemptFP, reply>>

Fingerprint(t) == <<gPrincipal[t], gInstance[t], gProfile[t], gRequest[t],
                    gAction[t], gTicket[t], gExpiry[t]>>

IdentityMatches(c, t) == /\ gPrincipal[t] = ClientPrincipal(c)
                         /\ gInstance[t] = ClientInstance(c)
                         /\ gProfile[t] = ClientProfile(c)

FreshPending(c, t) == /\ attemptToken[c] = t
                      /\ attemptFP[c] = Fingerprint(t)
                      /\ IdentityMatches(c, t)
                      /\ gState[t] = "PENDING"
                      /\ now < gExpiry[t]

Init ==
    /\ now = 0
    /\ gState = [t \in Tokens |-> "UNUSED"]
    /\ gPrincipal = [t \in Tokens |-> NoPrincipal]
    /\ gInstance = [t \in Tokens |-> NoInstance]
    /\ gProfile = [t \in Tokens |-> NoProfile]
    /\ gRequest = [t \in Tokens |-> NoRequest]
    /\ gAction = [t \in Tokens |-> NoAction]
    /\ gTicket = [t \in Tokens |-> NoTicket]
    /\ gExpiry = [t \in Tokens |-> 0]
    /\ commitAt = [t \in Tokens |-> NoTime]
    /\ committedBy = [t \in Tokens |-> NoPrincipal]
    /\ requestUsed = {}
    /\ ticketForRequest = [r \in Requests |-> NoTicket]
    /\ effectCount = [t \in Tokens |-> 0]
    /\ reviewedToken = [c \in Clients |-> NoToken]
    /\ reviewedFP = [c \in Clients |-> <<>>]
    /\ attemptToken = [c \in Clients |-> NoToken]
    /\ attemptFP = [c \in Clients |-> <<>>]
    /\ reply = [c \in Clients |-> "NONE"]

Prepare ==
    \E t \in Tokens:
    \E p \in Principals:
    \E i \in Instances:
    \E ph \in Profiles:
    \E r \in Requests:
    \E ticket \in Tickets:
        /\ gState[t] = "UNUSED"
        /\ r \notin requestUsed
        /\ Authorized(p, i, ph, CreateTicket, ticket)
        /\ gState' = [gState EXCEPT ![t] = "PENDING"]
        /\ gPrincipal' = [gPrincipal EXCEPT ![t] = p]
        /\ gInstance' = [gInstance EXCEPT ![t] = i]
        /\ gProfile' = [gProfile EXCEPT ![t] = ph]
        /\ gRequest' = [gRequest EXCEPT ![t] = r]
        /\ gAction' = [gAction EXCEPT ![t] = CreateTicket]
        /\ gTicket' = [gTicket EXCEPT ![t] = ticket]
        /\ gExpiry' = [gExpiry EXCEPT ![t] = now + 1]
        /\ requestUsed' = requestUsed \cup {r}
        /\ UNCHANGED <<now, commitAt, committedBy, ticketForRequest, effectCount, reviewedToken, reviewedFP,
                        attemptToken, attemptFP, reply>>

Review(c, t) ==
    /\ c \in Clients /\ t \in Tokens
    /\ IdentityMatches(c, t)
    /\ gState[t] = "PENDING" /\ now < gExpiry[t]
    /\ reviewedToken' = [reviewedToken EXCEPT ![c] = t]
    /\ reviewedFP' = [reviewedFP EXCEPT ![c] = Fingerprint(t)]
    /\ reply' = [reply EXCEPT ![c] = "REVIEWED"]
    /\ UNCHANGED <<now, gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
                    gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
                    attemptToken, attemptFP>>

BeginConfirm(c) ==
    /\ c \in Clients /\ reviewedToken[c] # NoToken
    /\ attemptToken' = [attemptToken EXCEPT ![c] = reviewedToken[c]]
    /\ attemptFP' = [attemptFP EXCEPT ![c] = reviewedFP[c]]
    /\ UNCHANGED <<now, gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
                    gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
                    reviewedToken, reviewedFP, reply>>

Commit(c) ==
    \E t \in Tokens:
        /\ c \in Clients /\ FreshPending(c, t)
        /\ ticketForRequest[gRequest[t]] = NoTicket
        /\ gState' = [gState EXCEPT ![t] = "COMMITTED"]
        /\ commitAt' = [commitAt EXCEPT ![t] = now]
        /\ committedBy' = [committedBy EXCEPT ![t] = c]
        /\ ticketForRequest' = [ticketForRequest EXCEPT ![gRequest[t]] = gTicket[t]]
        /\ effectCount' = [effectCount EXCEPT ![t] = @ + 1]
        /\ attemptToken' = [attemptToken EXCEPT ![c] = NoToken]
        /\ attemptFP' = [attemptFP EXCEPT ![c] = <<>>]
        /\ reply' = [reply EXCEPT ![c] = "AWAITING_DELIVERY"]
        /\ UNCHANGED <<now, gPrincipal, gInstance, gProfile, gRequest, gAction,
                        gTicket, gExpiry, requestUsed, reviewedToken, reviewedFP>>

Block(c) ==
    \E t \in Tokens:
        /\ c \in Clients /\ attemptToken[c] = t /\ ~FreshPending(c, t)
        /\ attemptToken' = [attemptToken EXCEPT ![c] = NoToken]
        /\ attemptFP' = [attemptFP EXCEPT ![c] = <<>>]
        /\ reply' = [reply EXCEPT ![c] = "BLOCKED"]
        /\ IF IdentityMatches(c, t) /\ gState[t] = "PENDING" /\ now >= gExpiry[t]
              THEN gState' = [gState EXCEPT ![t] = "EXPIRED"]
              ELSE UNCHANGED gState
        /\ UNCHANGED <<now, gPrincipal, gInstance, gProfile, gRequest, gAction,
                        gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
                        reviewedToken, reviewedFP>>

DeliverCreated(c) ==
    /\ c \in Clients /\ reply[c] = "AWAITING_DELIVERY"
    /\ reply' = [reply EXCEPT ![c] = "CREATED"]
    /\ UNCHANGED <<now, gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
                    gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
                    reviewedToken, reviewedFP, attemptToken, attemptFP>>

LoseCreatedResponse(c) ==
    /\ c \in Clients /\ reply[c] = "AWAITING_DELIVERY"
    /\ reply' = [reply EXCEPT ![c] = "UNKNOWN"]
    /\ UNCHANGED <<now, gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
                    gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
                    reviewedToken, reviewedFP, attemptToken, attemptFP>>

Tick ==
    /\ now < TimeBound
    /\ now' = now + 1
    /\ UNCHANGED <<gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
                    gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
                    reviewedToken, reviewedFP, attemptToken, attemptFP, reply>>


ForgedConfirm(c, t) ==
    /\ c \in Clients /\ t \in Tokens /\ gState[t] # "UNUSED"
    /\ attemptToken' = [attemptToken EXCEPT ![c] = t]
    /\ \E fp \in {Fingerprint(t), <<>>}: attemptFP' = [attemptFP EXCEPT ![c] = fp]
    /\ UNCHANGED <<now, gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
                    gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
                    reviewedToken, reviewedFP, reply>>

LoseRequest(c) ==
    /\ c \in Clients /\ attemptToken[c] # NoToken
    /\ attemptToken' = [attemptToken EXCEPT ![c] = NoToken]
    /\ attemptFP' = [attemptFP EXCEPT ![c] = <<>>]
    /\ reply' = [reply EXCEPT ![c] = "UNKNOWN"]
    /\ UNCHANGED <<now, gState, gPrincipal, gInstance, gProfile, gRequest, gAction,
                    gTicket, gExpiry, commitAt, committedBy, requestUsed, ticketForRequest, effectCount,
                    reviewedToken, reviewedFP>>

CommittedIdentityMatches ==
    \A t \in Tokens: gState[t] = "COMMITTED" => IdentityMatches(committedBy[t], t)

Next == Prepare \/ (\E c \in Clients, t \in Tokens: Review(c, t)) \/
        (\E c \in Clients: BeginConfirm(c)) \/ (\E c \in Clients: Commit(c)) \/
        (\E c \in Clients: Block(c)) \/ (\E c \in Clients: DeliverCreated(c)) \/
        (\E c \in Clients: LoseCreatedResponse(c)) \/
        (\E c \in Clients, t \in Tokens: ForgedConfirm(c, t)) \/
        (\E c \in Clients: LoseRequest(c)) \/ Tick

Spec == Init /\ [][Next]_Vars

TypeOK ==
    /\ now \in 0..TimeBound
    /\ gState \in [Tokens -> GrantStates]
    /\ gPrincipal \in [Tokens -> (Principals \cup {NoPrincipal})]
    /\ gInstance \in [Tokens -> (Instances \cup {NoInstance})]
    /\ gProfile \in [Tokens -> (Profiles \cup {NoProfile})]
    /\ gRequest \in [Tokens -> (Requests \cup {NoRequest})]
    /\ gAction \in [Tokens -> ({CreateTicket} \cup {NoAction})]
    /\ gTicket \in [Tokens -> (Tickets \cup {NoTicket})]
    /\ gExpiry \in [Tokens -> Nat]
    /\ commitAt \in [Tokens -> ((0..TimeBound) \cup {NoTime})]
    /\ requestUsed \subseteq Requests
    /\ ticketForRequest \in [Requests -> (Tickets \cup {NoTicket})]
    /\ effectCount \in [Tokens -> Nat]
    /\ reviewedToken \in [Clients -> (Tokens \cup {NoToken})]
    /\ attemptToken \in [Clients -> (Tokens \cup {NoToken})]
    /\ reply \in [Clients -> Replies]

TicketIsHostAuthorized ==
    \A r \in Requests:
      ticketForRequest[r] # NoTicket =>
        \E t \in Tokens:
          /\ gState[t] = "COMMITTED" /\ gRequest[t] = r
          /\ gTicket[t] = ticketForRequest[r]
          /\ Authorized(gPrincipal[t], gInstance[t], gProfile[t], gAction[t], gTicket[t])

AtMostOneCommittedGrantPerRequest ==
    \A r \in Requests:
      Cardinality({t \in Tokens : gState[t] = "COMMITTED" /\ gRequest[t] = r}) <= 1

AtMostOneEffectPerGrant == \A t \in Tokens: effectCount[t] <= 1

NoCommittedExpiredGrant == \A t \in Tokens: gState[t] = "COMMITTED" => commitAt[t] < gExpiry[t]

=============================================================================
