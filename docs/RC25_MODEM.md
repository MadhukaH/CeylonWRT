# RC25 LT72-A recovery evidence

RC24, TOZED ZLT S12 PRO, one instrumented cold boot. Times are Linux uptime seconds from a temporary diagnostic sms_tool wrapper. Only terminal responses were retained here.

| Start | End | Operation | Response |
|---|---|---|---|
|50.15|50.16|write B3+B8+B40|OK|
|50.18|54.06|CFUN=0|OK|
|55.09|55.10|CFUN=1|+CME ERROR: 4|
|57.13|57.14|CFUN?|+CME ERROR: 4|
|57.15|57.17|CFUN=1|+CME ERROR: 4|
|59.19|59.20|CFUN?|+CME ERROR: 4|
|59.22|59.23|CFUN=1|OK|

The first two enables fell inside a period of transient rejection. The second query failed only 0.02 s before an enable succeeded. A failed query cannot establish radio state. The trace does not establish a universal readiness threshold, an internal modem fault or the cause of a separate failed disable.

RC24 restored the zero mask on attempt one. AcT 16 was transient. After one watchdog LTE reconnect the unit reported AcT 7, CFUN 1, matching bands, LTE_4 up on usb0 and successful ping (3/3) and DNS. Original handler bytes and 22 configuration hashes were verified after removing instrumentation.

RC25 defers enable for six seconds after disable, still retries, and handles missing enable acknowledgement only with prior disable evidence and repeated ON observations. Two consecutive matching masks are required before saving. The extra checks can add latency. Validate on hardware before claiming a timing improvement or stable clearance.
