#!/bin/sh
# Run from this directory.  Set JAVA and TLA_JAR to audited local tool paths.
set -eu
: "${JAVA:?set JAVA to a Java 11+ executable}"
: "${TLA_JAR:?set TLA_JAR to official tla2tools.jar}"
mkdir -p logs traces states-main states-fault
"$JAVA" -version > logs/java-version.log 2>&1
shasum -a 256 "$TLA_JAR" NPBBroker.tla NPBBrokerMC.cfg NPBBrokerReplayFault.tla NPBBrokerReplayFaultMC.cfg > logs/sha256sums.txt
"$JAVA" -XX:+UseParallelGC -jar "$TLA_JAR" -workers 1 -deadlock -metadir states-main -config NPBBrokerMC.cfg NPBBroker.tla > logs/NPBBrokerMC.log 2>&1
grep -F "Model checking completed. No error has been found." logs/NPBBrokerMC.log > /dev/null
set +e
"$JAVA" -XX:+UseParallelGC -jar "$TLA_JAR" -workers 1 -deadlock -metadir states-fault -dumpTrace json traces/replay-fault.json -config NPBBrokerReplayFaultMC.cfg NPBBrokerReplayFault.tla > logs/NPBBrokerReplayFaultMC.log 2>&1
fault_status=$?
set -e
printf '%s\n' "$fault_status" > logs/replay-fault-exit-status.txt
test "$fault_status" -ne 0
grep -F "Invariant AtMostOneEffectPerGrant is violated" logs/NPBBrokerReplayFaultMC.log > /dev/null
test -s traces/replay-fault.json
