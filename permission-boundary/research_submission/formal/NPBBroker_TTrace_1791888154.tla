---- MODULE NPBBroker_TTrace_1791888154 ----
EXTENDS Sequences, TLCExt, NPBBroker, Toolbox, Naturals, TLC, NPBBroker_TEConstants

_expression ==
    LET NPBBroker_TEExpression == INSTANCE NPBBroker_TEExpression
    IN NPBBroker_TEExpression!expression
----

_trace ==
    LET NPBBroker_TETrace == INSTANCE NPBBroker_TETrace
    IN NPBBroker_TETrace!trace
----

_inv ==
    ~(
        TLCGet("level") = Len(_TETrace)
        /\
        attemptFP = ((c1 :> "" @@ c2 :> "" @@ c3 :> ""))
        /\
        gState = ((K1 :> "PENDING" @@ K2 :> "PENDING"))
        /\
        requestUsed = ({R1, R2})
        /\
        gProfile = ((K1 :> P1 @@ K2 :> P1))
        /\
        reviewedFP = ((c1 :> "" @@ c2 :> "" @@ c3 :> ""))
        /\
        gInstance = ((K1 :> I1 @@ K2 :> I1))
        /\
        gRequest = ((K1 :> R1 @@ K2 :> R2))
        /\
        effectCount = ((K1 :> 0 @@ K2 :> 0))
        /\
        gAction = ((K1 :> CreateTicket @@ K2 :> CreateTicket))
        /\
        reviewedToken = ((c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken))
        /\
        gExpiry = ((K1 :> 1 @@ K2 :> 1))
        /\
        now = (2)
        /\
        ticketForRequest = ((R1 :> NoTicket @@ R2 :> NoTicket))
        /\
        gPrincipal = ((K1 :> Alice @@ K2 :> Alice))
        /\
        attemptToken = ((c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken))
        /\
        reply = ((c1 :> "NONE" @@ c2 :> "NONE" @@ c3 :> "NONE"))
        /\
        gTicket = ((K1 :> T1 @@ K2 :> T1))
    )
----

_init ==
    /\ reviewedToken = _TETrace[1].reviewedToken
    /\ gAction = _TETrace[1].gAction
    /\ requestUsed = _TETrace[1].requestUsed
    /\ gExpiry = _TETrace[1].gExpiry
    /\ reviewedFP = _TETrace[1].reviewedFP
    /\ gProfile = _TETrace[1].gProfile
    /\ gInstance = _TETrace[1].gInstance
    /\ now = _TETrace[1].now
    /\ reply = _TETrace[1].reply
    /\ gRequest = _TETrace[1].gRequest
    /\ effectCount = _TETrace[1].effectCount
    /\ attemptFP = _TETrace[1].attemptFP
    /\ attemptToken = _TETrace[1].attemptToken
    /\ gPrincipal = _TETrace[1].gPrincipal
    /\ gTicket = _TETrace[1].gTicket
    /\ gState = _TETrace[1].gState
    /\ ticketForRequest = _TETrace[1].ticketForRequest
----

_next ==
    /\ \E i,j \in DOMAIN _TETrace:
        /\ \/ /\ j = i + 1
              /\ i = TLCGet("level")
        /\ reviewedToken  = _TETrace[i].reviewedToken
        /\ reviewedToken' = _TETrace[j].reviewedToken
        /\ gAction  = _TETrace[i].gAction
        /\ gAction' = _TETrace[j].gAction
        /\ requestUsed  = _TETrace[i].requestUsed
        /\ requestUsed' = _TETrace[j].requestUsed
        /\ gExpiry  = _TETrace[i].gExpiry
        /\ gExpiry' = _TETrace[j].gExpiry
        /\ reviewedFP  = _TETrace[i].reviewedFP
        /\ reviewedFP' = _TETrace[j].reviewedFP
        /\ gProfile  = _TETrace[i].gProfile
        /\ gProfile' = _TETrace[j].gProfile
        /\ gInstance  = _TETrace[i].gInstance
        /\ gInstance' = _TETrace[j].gInstance
        /\ now  = _TETrace[i].now
        /\ now' = _TETrace[j].now
        /\ reply  = _TETrace[i].reply
        /\ reply' = _TETrace[j].reply
        /\ gRequest  = _TETrace[i].gRequest
        /\ gRequest' = _TETrace[j].gRequest
        /\ effectCount  = _TETrace[i].effectCount
        /\ effectCount' = _TETrace[j].effectCount
        /\ attemptFP  = _TETrace[i].attemptFP
        /\ attemptFP' = _TETrace[j].attemptFP
        /\ attemptToken  = _TETrace[i].attemptToken
        /\ attemptToken' = _TETrace[j].attemptToken
        /\ gPrincipal  = _TETrace[i].gPrincipal
        /\ gPrincipal' = _TETrace[j].gPrincipal
        /\ gTicket  = _TETrace[i].gTicket
        /\ gTicket' = _TETrace[j].gTicket
        /\ gState  = _TETrace[i].gState
        /\ gState' = _TETrace[j].gState
        /\ ticketForRequest  = _TETrace[i].ticketForRequest
        /\ ticketForRequest' = _TETrace[j].ticketForRequest

\* Uncomment the ASSUME below to write the states of the error trace
\* to the given file in Json format. Note that you can pass any tuple
\* to `JsonSerialize`. For example, a sub-sequence of _TETrace.
    \* ASSUME
    \*     LET J == INSTANCE Json
    \*         IN J!JsonSerialize("NPBBroker_TTrace_1791888154.json", _TETrace)

=============================================================================

 Note that you can extract this module `NPBBroker_TEExpression`
  to a dedicated file to reuse `expression` (the module in the 
  dedicated `NPBBroker_TEExpression.tla` file takes precedence 
  over the module `NPBBroker_TEExpression` below).

---- MODULE NPBBroker_TEExpression ----
EXTENDS Sequences, TLCExt, NPBBroker, Toolbox, Naturals, TLC, NPBBroker_TEConstants

expression == 
    [
        \* To hide variables of the `NPBBroker` spec from the error trace,
        \* remove the variables below.  The trace will be written in the order
        \* of the fields of this record.
        reviewedToken |-> reviewedToken
        ,gAction |-> gAction
        ,requestUsed |-> requestUsed
        ,gExpiry |-> gExpiry
        ,reviewedFP |-> reviewedFP
        ,gProfile |-> gProfile
        ,gInstance |-> gInstance
        ,now |-> now
        ,reply |-> reply
        ,gRequest |-> gRequest
        ,effectCount |-> effectCount
        ,attemptFP |-> attemptFP
        ,attemptToken |-> attemptToken
        ,gPrincipal |-> gPrincipal
        ,gTicket |-> gTicket
        ,gState |-> gState
        ,ticketForRequest |-> ticketForRequest
        
        \* Put additional constant-, state-, and action-level expressions here:
        \* ,_stateNumber |-> _TEPosition
        \* ,_reviewedTokenUnchanged |-> reviewedToken = reviewedToken'
        
        \* Format the `reviewedToken` variable as Json value.
        \* ,_reviewedTokenJson |->
        \*     LET J == INSTANCE Json
        \*     IN J!ToJson(reviewedToken)
        
        \* Lastly, you may build expressions over arbitrary sets of states by
        \* leveraging the _TETrace operator.  For example, this is how to
        \* count the number of times a spec variable changed up to the current
        \* state in the trace.
        \* ,_reviewedTokenModCount |->
        \*     LET F[s \in DOMAIN _TETrace] ==
        \*         IF s = 1 THEN 0
        \*         ELSE IF _TETrace[s].reviewedToken # _TETrace[s-1].reviewedToken
        \*             THEN 1 + F[s-1] ELSE F[s-1]
        \*     IN F[_TEPosition - 1]
    ]

=============================================================================



Parsing and semantic processing can take forever if the trace below is long.
 In this case, it is advised to uncomment the module below to deserialize the
 trace from a generated binary file.

\*
\*---- MODULE NPBBroker_TETrace ----
\*EXTENDS IOUtils, NPBBroker, TLC, NPBBroker_TEConstants
\*
\*trace == IODeserialize("NPBBroker_TTrace_1791888154.bin", TRUE)
\*
\*=============================================================================
\*

---- MODULE NPBBroker_TETrace ----
EXTENDS NPBBroker, TLC, NPBBroker_TEConstants

trace == 
    <<
    ([attemptFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gState |-> (K1 :> "UNUSED" @@ K2 :> "UNUSED"),requestUsed |-> {},gProfile |-> (K1 :> NoProfile @@ K2 :> NoProfile),reviewedFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gInstance |-> (K1 :> NoInstance @@ K2 :> NoInstance),gRequest |-> (K1 :> NoRequest @@ K2 :> NoRequest),effectCount |-> (K1 :> 0 @@ K2 :> 0),gAction |-> (K1 :> NoAction @@ K2 :> NoAction),reviewedToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),gExpiry |-> (K1 :> 0 @@ K2 :> 0),now |-> 0,ticketForRequest |-> (R1 :> NoTicket @@ R2 :> NoTicket),gPrincipal |-> (K1 :> NoPrincipal @@ K2 :> NoPrincipal),attemptToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),reply |-> (c1 :> "NONE" @@ c2 :> "NONE" @@ c3 :> "NONE"),gTicket |-> (K1 :> NoTicket @@ K2 :> NoTicket)]),
    ([attemptFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gState |-> (K1 :> "PENDING" @@ K2 :> "UNUSED"),requestUsed |-> {R1},gProfile |-> (K1 :> P1 @@ K2 :> NoProfile),reviewedFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gInstance |-> (K1 :> I1 @@ K2 :> NoInstance),gRequest |-> (K1 :> R1 @@ K2 :> NoRequest),effectCount |-> (K1 :> 0 @@ K2 :> 0),gAction |-> (K1 :> CreateTicket @@ K2 :> NoAction),reviewedToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),gExpiry |-> (K1 :> 1 @@ K2 :> 0),now |-> 0,ticketForRequest |-> (R1 :> NoTicket @@ R2 :> NoTicket),gPrincipal |-> (K1 :> Alice @@ K2 :> NoPrincipal),attemptToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),reply |-> (c1 :> "NONE" @@ c2 :> "NONE" @@ c3 :> "NONE"),gTicket |-> (K1 :> T1 @@ K2 :> NoTicket)]),
    ([attemptFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gState |-> (K1 :> "PENDING" @@ K2 :> "PENDING"),requestUsed |-> {R1, R2},gProfile |-> (K1 :> P1 @@ K2 :> P1),reviewedFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gInstance |-> (K1 :> I1 @@ K2 :> I1),gRequest |-> (K1 :> R1 @@ K2 :> R2),effectCount |-> (K1 :> 0 @@ K2 :> 0),gAction |-> (K1 :> CreateTicket @@ K2 :> CreateTicket),reviewedToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),gExpiry |-> (K1 :> 1 @@ K2 :> 1),now |-> 0,ticketForRequest |-> (R1 :> NoTicket @@ R2 :> NoTicket),gPrincipal |-> (K1 :> Alice @@ K2 :> Alice),attemptToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),reply |-> (c1 :> "NONE" @@ c2 :> "NONE" @@ c3 :> "NONE"),gTicket |-> (K1 :> T1 @@ K2 :> T1)]),
    ([attemptFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gState |-> (K1 :> "PENDING" @@ K2 :> "PENDING"),requestUsed |-> {R1, R2},gProfile |-> (K1 :> P1 @@ K2 :> P1),reviewedFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gInstance |-> (K1 :> I1 @@ K2 :> I1),gRequest |-> (K1 :> R1 @@ K2 :> R2),effectCount |-> (K1 :> 0 @@ K2 :> 0),gAction |-> (K1 :> CreateTicket @@ K2 :> CreateTicket),reviewedToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),gExpiry |-> (K1 :> 1 @@ K2 :> 1),now |-> 1,ticketForRequest |-> (R1 :> NoTicket @@ R2 :> NoTicket),gPrincipal |-> (K1 :> Alice @@ K2 :> Alice),attemptToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),reply |-> (c1 :> "NONE" @@ c2 :> "NONE" @@ c3 :> "NONE"),gTicket |-> (K1 :> T1 @@ K2 :> T1)]),
    ([attemptFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gState |-> (K1 :> "PENDING" @@ K2 :> "PENDING"),requestUsed |-> {R1, R2},gProfile |-> (K1 :> P1 @@ K2 :> P1),reviewedFP |-> (c1 :> "" @@ c2 :> "" @@ c3 :> ""),gInstance |-> (K1 :> I1 @@ K2 :> I1),gRequest |-> (K1 :> R1 @@ K2 :> R2),effectCount |-> (K1 :> 0 @@ K2 :> 0),gAction |-> (K1 :> CreateTicket @@ K2 :> CreateTicket),reviewedToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),gExpiry |-> (K1 :> 1 @@ K2 :> 1),now |-> 2,ticketForRequest |-> (R1 :> NoTicket @@ R2 :> NoTicket),gPrincipal |-> (K1 :> Alice @@ K2 :> Alice),attemptToken |-> (c1 :> NoToken @@ c2 :> NoToken @@ c3 :> NoToken),reply |-> (c1 :> "NONE" @@ c2 :> "NONE" @@ c3 :> "NONE"),gTicket |-> (K1 :> T1 @@ K2 :> T1)])
    >>
----


=============================================================================

---- MODULE NPBBroker_TEConstants ----
EXTENDS NPBBroker

CONSTANTS R1, R2, T1, T2, K1, K2, c1, c2, c3

=============================================================================

---- CONFIG NPBBroker_TTrace_1791888154 ----
CONSTANTS
    Principals = { Alice , Bob }
    Instances = { I1 , I2 }
    Profiles = { P1 , P2 }
    Requests = { R1 , R2 }
    Tickets = { T1 , T2 }
    Tokens = { K1 , K2 }
    Clients = { c1 , c2 , c3 }
    Alice = Alice
    Bob = Bob
    I1 = I1
    I2 = I2
    P1 = P1
    P2 = P2
    CreateTicket = CreateTicket
    NoToken = NoToken
    NoTicket = NoTicket
    NoRequest = NoRequest
    NoPrincipal = NoPrincipal
    NoInstance = NoInstance
    NoProfile = NoProfile
    NoAction = NoAction
    TimeBound = 2
    c1 = c1
    c2 = c2
    R2 = R2
    K1 = K1
    Alice = Alice
    Bob = Bob
    I2 = I2
    R1 = R1
    NoInstance = NoInstance
    NoProfile = NoProfile
    CreateTicket = CreateTicket
    NoRequest = NoRequest
    NoToken = NoToken
    NoTicket = NoTicket
    NoPrincipal = NoPrincipal
    NoAction = NoAction
    P1 = P1
    P2 = P2
    I1 = I1
    T1 = T1
    T2 = T2
    K2 = K2
    c3 = c3

INVARIANT
    _inv

CHECK_DEADLOCK
    \* CHECK_DEADLOCK off because of PROPERTY or INVARIANT above.
    FALSE

INIT
    _init

NEXT
    _next

CONSTANT
    _TETrace <- _trace

ALIAS
    _expression
=============================================================================
\* Generated on Tue Oct 13 16:12:35 IST 2026