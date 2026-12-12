# TODO

## Table of Contents

- [TODO](#todo)
  - [Table of Contents](#table-of-contents)
  - [Data Operations](#data-operations)
    - [Basic Data Operations](#basic-data-operations)
    - [Typed Operations](#typed-operations)
    - [Advanced Data Operations](#advanced-data-operations)
  - [Key Operations](#key-operations)
    - [Basic Key Operations](#basic-key-operations)
    - [Expiration](#expiration)
  - [Transactions](#transactions)
    - [Transaction Lifecycle](#transaction-lifecycle)
    - [Transaction Storage](#transaction-storage)
    - [Command Queuing](#command-queuing)
    - [Execution Semantics](#execution-semantics)
    - [Testing](#testing)
  - [Server Operations](#server-operations)
    - [Connection Management](#connection-management)
    - [Server Information](#server-information)
    - [Persistence](#persistence)
    - [Lifecycle](#lifecycle)
  - [Protocol \& Serialization](#protocol--serialization)
    - [Request Parsing](#request-parsing)
    - [Response Serialization](#response-serialization)
    - [Protocol Edge Cases](#protocol-edge-cases)
  - [Engine \& Storage](#engine--storage)
    - [KVStore](#kvstore)
    - [Engine Operations](#engine-operations)
  - [Server Infrastructure](#server-infrastructure)
  - [Testing \& Documentation](#testing--documentation)
    - [Common Testing](#common-testing)
    - [Documentation](#documentation)

## Data Operations

### Basic Data Operations

- [x] SET `SET key value`. Set value.
- [x] GET `GET key`. Return a value.
- [x] KEYS `KEYS`. Return all keys.
- [x] EXISTS `EXISTS key`. Return whether a key exists or not.
- [x] DELETE `DELETE key`. Remove a key.
- [x] MSET `MSET key value ...`. Set multiple values.
- [x] SETNX `SETNX key value`. Set a value only if the key doesn't exist.
- [x] GETSET `GETSET key value`. Replace a value and return the previous value.
- [x] APPEND `APPEND key value`. Append data to an existing string or blob.
- [x] INCR `INCR key`. Increment an integer value by 1.
- [x] DECR `DECR key`. Decrement an integer value by 1.
- [x] INCRBY `INCRBY key amount`. Increment an integer value by the specified amount.
- [x] DECRBY `DECRBY key amount`. Decrement an integer value by the specified amount.
- [x] STRLEN `STRLEN key`. Return the length of a string or blob.

### Typed Operations

- [x] SETTYPED `SETTYPED key type value`. Set a value with an explicitly specified type.
- [x] MGET `MGET key ...`. Retrieve multiple values.
- [x] MGETTYPE `MGETTYPE key ...`. Retrieve the types of multiple values.
- [x] TYPEOF `TYPEOF key`. Retrieve the type of a stored value.
- [x] Implement typed value serialization and deserialization.
- [x] Implement validation for type declarations and value conversion.
- [x] Define behavior for operations performed against incompatible value types.

### Advanced Data Operations

- [x] Hash Implementations
  - [x] HSET `HSET key field value field value`. Hash SET
  - [x] HGET `HGET key field`
  - [x] HMGET `HMGET key field ...`
  - [x] HGETALL `HGETALL key`
  - [x] HDEL `HDEL key`
  - [x] HEXISTS `HEXISTS key field`
  - [x] HKEYS `HKEYS key`
  - [x] HVALS `HVALS key`
  - [x] HLEN `HLEN key`
  - [x] HINCRBY `HINCRBY key field value by`
- [ ] List Implementations
  - [x] LPUSH `LPUSH key value ...`. Insert element at the beginning
  - [x] RPUSH `RPUSH key value ...`. Insert element at the end
  - [x] LPOP `LPOP key`. Return and remove the first element
  - [x] RPOP `RPOP key`. Return and remove the last element
  - [x] LRANGE `LRANGE key start stop`. Retrieve range of elements
  - [x] LLEN `LLEN key`. Return the length
  - [ ] LINDEX `LINDEX key index`. Return an item of an index.
  - [ ] LSET `LSET key index value`. Set an value to an index.
  - [ ] LREM `LREM key count value`. Remove matching `value` up to `count`
  - [ ] LTRIM `LTRIM key start stop`. Keep only the sliced parts with `start` to the `end`.
  - [x] LGETALL `LGETALL key`. Return all members.
- [ ] Set Implementation
  - [ ] SADD `SADD key member ...`. Add members
  - [ ] SREM `SREM key member ...`. Remove members.
  - [ ] SMEMBERS `SMEMBERS key`. Retrieve all members.
  - [ ] SISMEMBER `SISMEMBER key value`. Check whether a member exists.
  - [ ] SLEN `SLEN key`. Return the length/count.
  - [ ] SPOP `SPOP key`. Remove and return a random member.
  - [ ] SRANDMEM `SRANDMEM`. Return a random member.
  - [ ] SUNION `SUNION key ...`. Return the union of sets.
  - [ ] SINTER `SINTER key ...`. Return the intersection.
  - [ ] SDIFF `SDIFF key ...`. Return the differences.
- [ ] Sorted Set Implementation
  - [ ] ZADD `ZADD key score member`. Add a member with score.
  - [ ] ZREM `ZREM key member`. Remove a member.
  - [ ] ZSCORE `ZSCORE key member`. Retrieve a member's score.
  - [ ] ZRANK `ZRANK key`. Return in ascending rank.
  - [ ] ZREVRANK `ZREVRANK key`. Return in descending rank.
  - [ ] ZRANGE `ZRANGE key start stop`. Return sized members in ascending rank
  - [ ] ZREVRANGE `ZREVRANGE key start stop`. Return sized members in descending rank.
  - [ ] ZLEN `ZLEN key`. Return the size.
  - [ ] ZCOUNT `ZCOUNT key min max`. Count the size within the range.
  - [ ] ZINCRBY `ZINCRBY key amount member`. Increment a member's score.

## Key Operations

### Basic Key Operations

- [x] DELETE `DELETE key ...`. Delete one or multiple keys.
- [x] EXISTS `EXISTS key ...`. Check whether keys exist.
- [x] CLEAR `CLEAR`. Remove all stored keys.
- [x] DBSIZE `DBSIZE`. Return the number of stored keys.
- [x] KEYS `KEYS pattern`. Retrieve keys matching a pattern.
- [x] RENAME `RENAME key new`. Rename a key.

### Expiration

- [x] EXPIRE `EXPIRE key seconds`. Set the key's expiration time in seconds.
- [x] PEXPIRE `PEXPIRE key ms`. Set the key's expiration time in milliseconds.
- [x] EXPIREAT `EXPIREAT key <ts>`. Set the key's expiration to an absolute timestamp.
- [x] TTL `TTL key`. Return the key's remaining time to live in seconds.
- [x] PTTL `PTTL key`. Return the key's remaining time to live in milliseconds.
- [x] PERSIST `PERSIST key`. Remove the key's expiration time.
- [x] Implement automatic expiration checks when accessing keys.
- [x] Ensure expired keys are treated as nonexistent.
- [x] Ensure expiration metadata is preserved or appropriately discarded during key operations. (???)

## Transactions

### Transaction Lifecycle

- [ ] START
  - [ ] Initialize a transaction for the current connection.
  - [ ] Enter transaction mode.
  - [ ] Reject nested transactions.
  - [ ] Ensure transaction state is isolated between connections.

- [ ] EXEC
  - [ ] Execute all queued commands sequentially.
  - [ ] Return individual command results.
  - [ ] Clear the transaction queue after execution.
  - [ ] Exit transaction mode after execution.
  - [ ] Handle empty transactions.
  - [ ] Handle command execution failures.

- [ ] DISCARD
  - [ ] Discard all queued commands.
  - [ ] Clear the transaction queue.
  - [ ] Exit transaction mode.

### Transaction Storage

- [ ] Context-dependent transaction storage.
  - [ ] Associate transaction state with its owning connection.
  - [ ] Maintain an independent command queue per connection.
  - [ ] Prevent commands from leaking between transaction contexts.
  - [ ] Release transaction resources when the connection closes.

### Command Queuing

- [ ] Queue commands instead of executing them immediately.
- [ ] Validate command syntax and argument structure before queuing.
- [ ] Preserve command order.
- [ ] Define behavior for unsupported commands inside transactions.
- [ ] Define behavior for commands that modify transaction state.

### Execution Semantics

- [ ] Define transaction execution guarantees.
- [ ] Define behavior when an individual command fails.
- [ ] Define whether execution continues after a command failure.
- [ ] Ensure commands execute against the same KVStore.
- [ ] Define transaction behavior when keys expire during execution.

### Testing

- [ ] Test transaction lifecycle.
- [ ] Test multiple independent connections.
- [ ] Test command ordering.
- [ ] Test DISCARD behavior.
- [ ] Test empty transactions.
- [ ] Test invalid commands inside transactions.
- [ ] Test connection termination during a transaction.
- [ ] Test concurrent transactions.

## Server Operations

### Connection Management

- [x] CLIENT ID `CLIENT ID`. Retrieve the current client's connection ID.
- [x] CLIENT LIST `CLIENT LIST`. Retrieve all active client connections.
- [x] Implement connection ID generation and tracking.
- [x] Implement client connection registration and cleanup.

### Server Information

- [x] PING `PING`. Test server connectivity.
- [x] TIME `TIME`. Return the server's current time.
- [x] INFO `INFO [section]`. Return server information based on the requested section.

### Persistence

- [ ] SAVE `SAVE`. Persist all database data.
- [ ] BGSAVE `BGSAVE`. Persist all database data in the background.
- [ ] Implement custom binary snapshot format.
  - [ ] Define file magic and format version.
  - [ ] Define entry serialization (key, type, value, expires_at).
  - [ ] Support all registered Keevee data types.
  - [ ] Add corruption detection (checksums).
  - [ ] Implement snapshot loading and saving.
  - [ ] Discard expired entries during recovery.
- [ ] Implement custom binary append-only journal (AOF).
  - [ ] Define journal record framing (length, operation, checksum).
  - [ ] Implement state-based mutation records (PUT, DELETE).
  - [ ] Store resulting Entry state, including absolute expires_at.
  - [ ] Implement journal replay and recovery.
  - [ ] Detect and handle incomplete trailing records.
- [ ] Implement PersistenceManager.
  - [ ] Coordinate snapshot and journal operations.
  - [ ] Implement startup recovery.
  - [ ] Implement snapshot checkpointing.
  - [ ] Implement safe journal truncation after checkpointing.
  - [ ] Handle concurrent mutations during snapshot generation.
- [ ] Implement persistence configuration.
  - [ ] Support ephemeral, snapshot-only, journal-only, and hybrid modes.
  - [ ] Configurable snapshot intervals.
  - [ ] Configurable journal synchronization (always, everysec, no).
  - [ ] Implement journal compaction.

### Lifecycle

- [ ] SHUTDOWN `SHUTDOWN`. Gracefully shut down the database server.
- [x] Ensure active connections are properly closed during shutdown.
- [ ] Ensure pending operations are completed before shutdown.
- [ ] Ensure background persistence operations are handled safely.

## Protocol & Serialization

### Request Parsing

- [x] Implement reliable request framing. (Yeah, yeah, pretty reliable)
- [x] Support CRLF-delimited request headers.
- [x] Support length-prefixed raw payloads.
- [x] Ensure payload lengths are measured in bytes.
- [x] Handle partial headers and payloads.
- [x] Handle multiple requests received through a single connection.
- [x] Handle malformed requests and invalid arguments.
- [x] Define behavior for empty arguments and whitespace-containing values.

### Response Serialization

- [x] Standardize response prefixes and their semantics.
- [x] Implement success responses (`+`).
- [x] Implement error responses (`-`).
- [x] Implement integer responses (`:`).
- [x] Implement float responses (`#`).
- [x] Implement bulk/blob responses (`$`).
- [x] Implement null responses (`_`).
- [x] Implement typed response serialization.
- [x] Ensure client-side response parsing matches server-side serialization.

### Protocol Edge Cases

- [x] Resolve the `$` prefix collision between key-list responses and typed response headers.
- [ ] Ensure KEYS responses can represent arbitrary valid keys.
- [ ] Handle keys containing whitespace.
- [ ] Define behavior for empty keys.
- [ ] Ensure delimiters and special characters cannot break message framing.
- [ ] Add payload and header size limits.
- [ ] Add argument-count limits.

## Engine & Storage

### KVStore

- [x] Finalize the KVStore storage interface.
- [x] Keep direct internal storage access encapsulated.
- [x] Implement thread-safe storage access.
- [x] Use appropriate locking for compound operations.
- [x] Ensure atomicity of read-modify-write operations.
- [x] Ensure MSET and other multi-key operations have consistent atomicity guarantees.
- [x] Define consistent missing-key behavior across operations.

### Engine Operations

- [x] Separate data, keys, and common operations.
- [x] Implement shared operation utilities in `common.py`.
- [x] Keep command-specific semantics inside engine operations.
- [x] Ensure server commands delegate to engine operations rather than directly manipulating storage.
- [x] Ensure client commands mirror the supported server command interface.

## Server Infrastructure

- [x] Make the server concurrent.
- [x] Ensure connection failures do not affect other clients.
- [x] Ensure client disconnections are cleaned up correctly.
- [x] Ensure requests and responses remain ordered per connection.
- [x] Handle connection termination during incomplete requests.
- [x] Ensure concurrent operations cannot corrupt storage.
- [x] Implement graceful connection handling during shutdown.
- [x] Add basic server-side connection and request logging.

## Testing & Documentation

### Common Testing

- [ ] Test all implemented commands independently.
- [ ] Test missing-key behavior.
- [ ] Test invalid argument handling.
- [ ] Test incompatible value types.
- [ ] Test empty strings and binary payloads.
- [ ] Test keys containing whitespace and special characters.
- [ ] Test concurrent reads and writes.
- [ ] Test concurrent read-modify-write operations.
- [ ] Test expiration boundaries.
- [ ] Test multiple requests over a single connection.
- [ ] Test malformed and incomplete protocol messages.
- [ ] Test client disconnection and server shutdown.
- [ ] Test persistence and database recovery.

### Documentation

- [ ] Document supported commands and their syntax.
- [ ] Document command return values and error behavior.
- [ ] Document supported data types.
- [ ] Document the request and response protocol.
- [ ] Document client and server APIs.
- [ ] Document storage and engine architecture.
- [ ] Provide basic usage examples.
