%% POS AI-PHRASE
We delve into the cache layer before the release.
%% POS EVALUATION
Interestingly, the cache doubles the hit rate on cold starts.
%% POS SIGNPOST
In this section we will describe the cache eviction policy.
%% POS VERDICT
This gives a clean answer for the eviction order.
%% POS HEDGE
The cache may potentially drop entries under load.
%% POS NEG-FRAME
The cache is not just a buffer, but a scheduler for reads.
%% POS PERIPHRASIS
The data tell us that eviction runs too often.
%% POS METAPHOR
The eviction policy does the heavy lifting for the read path.
%% POS TEASER
The answer: a larger cache for the read path.
%% POS VAGUE
The new policy significantly reduces the miss rate.
%% POS INTENSIFIER
The new policy is extremely effective at night.
%% POS WORDY
We resize the cache in order to reduce misses.
%% POS PROCESS
This is the one fact the reader needs about eviction.
%% POS CLEFT
What the cache needs is a second eviction queue.
%% POS EMPHATIC
The eviction queue is useful in its own right.
%% POS DOUBLE-NEG
The result is not unlike the earlier benchmark.
%% POS COUNT-FRAME
Two consequences follow for the read path.
%% POS INTENSIFIER2
The new cache is far safer than the old one under load.
%% NEG INTENSIFIER2
The cache holds exactly 28 entries per shard.
%% POS METAPHOR2
The old resize schedule was a trap for new operators.
%% POS CITE-CONTENT
The eviction rule is as defined in [3] for all shards.
%% POS PATH
The eviction rule lives in src/cache/evict.py for now.
%% POS RUG
It can be shown that the queue never overflows.
%% POS TITLE
## What the cache does and why it matters to readers
%% POS TITLE-GESTURE
## Putting it together
%% POS EPIGRAPH
## Eviction
> All things must pass.
%% POS HEADING-CASE
## Eviction Policy Details
Text about eviction here.
## Read path and write path
Text about reads here.
%% POS DASH
The cache — which holds reads — evicts entries — oldest first — when the queue — now longer — fills up, and the writer then retries the batch.
%% POS LONG-SENT
The cache stores every read that the service performs against the primary database together with the time of the read, the shard that served it, the client that asked for it and the size of the payload, and it evicts the oldest entries first whenever the total size passes the configured limit for that shard.
%% POS PUNCHLINE
The cache stores every read that the service performs against the primary database together with the time of the read and the shard. It works.
%% NEG PUNCHLINE
The cache stores reads. It evicts old entries first.
%% POS ECHO
The cache stores recent database reads by shard key. Recent database reads are stored by shard key in the cache.
%% NEG ECHO
The cache stores recent reads by key. Writes bypass it and go straight to the primary database.
%% POS MIRROR
Three replicas can never serve the full load during a failover of the region. Six replicas always can.
%% POS ELLIPSIS
A small cache cannot hold the working set of the nightly batch job. A large one can.
%% NEG ELLIPSIS
The cache holds the working set.
%% POS COLON-REVEAL
The new policy helps: misses fall by a third on cold starts.
%% NEG COLON-REVEAL
The cache has three tiers: memory, disk and remote.
%% POS TRIAD
The new cache is fast, simple and reliable on every shard.
%% POS ORDINAL
First, the cache evicts old reads. Second, it compacts the index. Third, it flushes the log to disk.
%% POS MONOTONY
The cache keeps each recent read in memory here. The index keeps each shard key in order here. The writer keeps each batch in its queue here. The reader keeps each cursor in its slot here. The service keeps each client in its pool here. The monitor keeps each metric in its table here. The scheduler keeps each job in its heap here. The logger keeps each line in its buffer here. The router keeps each route in its table here.
%% POS PTR
The writer sends each batch to the primary database. That delay costs a second per batch.
%% NEG PTR
The writer sends each batch to the primary database. That batch then waits in the queue.
%% POS DANGLING
Comparing the two policies on the nightly job, the new cache serves a third more reads.
%% NEG DANGLING
Comparing the two policies on the nightly job, we find that the new cache serves more reads.
%% POS PRON
The writer passes the batch from the queue to the shard and the index, and it then waits for the log.
%% POS PROP
The writer drops stale reads before the flush. This keeps the shard small.
%% NEG PROP
The writer confirms that the batch arrived before the flush.
%% POS KIND
The writer and the reader share one queue; the latter also keeps a cursor.
%% POS REL
The difference is small for every shard on the cluster.
%% POS CHAIN
The writer flushes the batch to disk. It then waits. This keeps the order.
%% POS GARDEN
The batch sent to the primary database fails when the queue fills.
%% POS HEAVY
The batch that the writer sends to the primary database after the nightly compaction fails.
%% POS SVDIST
The writer, although it often stalls for several seconds under very heavy and bursty nightly load, flushes the batch.
%% POS PPCHAIN
The cache stores the size of the index of the shard of the primary database.
%% POS NSTACK
The asynchronous multi-region write-ahead replication log protocol handles failover.
%% POS PARTICIPLE
The cache evicts old reads at night, ensuring fast lookups for the morning batch.
%% POS APPOS
Redis, an in-memory key-value store with optional disk persistence, holds the cache.
%% POS MDD
The cache that the service that the operators who run the nightly batch job configured last week uses for every read of the primary database fails.
%% POS DEPTH
The writer checks whether the reader knows that the batch that the service sent after the queue that the scheduler owns filled was dropped.
%% POS COUNT-MISMATCH
The cache has four tiers:
- memory
- disk
- remote
%% NEG COUNT-MISMATCH
The cache has three tiers:
- memory
- disk
- remote
%% POS EMPH-NUM
The cache serves **85%** of reads from memory.
%% POS EMPH-WORD
The cache serves reads from memory, and the writer **never** blocks on it.
%% NEG EMPH-WORD
**Eviction:** the cache drops the oldest reads first.
%% POS ACRONYM
The cache cuts the p99 TTFB on every shard.
%% NEG ACRONYM
The cache cuts the time to first byte (TTFB) on every shard. TTFB falls by a third.
%% POS SPELLING-MIX
We optimise the cache for reads. Then we optimize the index for writes.
%% POS BULLET-ARG
- The cache evicts the oldest reads first because the oldest reads are the least likely to be read again, so evicting them keeps the hit rate high, and therefore the writer rarely blocks; hence the queue stays short under load, which means the nightly batch finishes on time and the morning reports arrive before the team starts work, as the dashboards show.
