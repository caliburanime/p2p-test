# P2P UDP Hole Punching Test

This repository contains a simple Python implementation to test P2P UDP hole punching with console output. It consists of a rendezvous server and a client.

## Files

- `server.py`: The rendezvous server that exchanges IP addresses and ports between clients.
- `client.py`: The client that registers with the server and attempts to connect to a peer.

## Prerequisites

- Python 3.x
- No external dependencies (uses standard library).

## Usage

### 1. Start the Server

Run the server on a machine that is accessible to both clients (e.g., a public server or a machine on the same LAN).

```bash
python3 server.py
```

The server will listen on `0.0.0.0:5000` by default and print all activities to the console.

### 2. Start Clients

Run two instances of the client on different machines (or different terminals). You need to specify the server's IP address.

**Client 1:**
```bash
python3 client.py --server-ip <SERVER_IP> --client-id 1 --message "Hello from Client 1"
```

**Client 2:**
```bash
python3 client.py --server-ip <SERVER_IP> --client-id 2 --message "Hello from Client 2"
```

Replace `<SERVER_IP>` with the IP address of the machine running `server.py`.

### 3. Verification

- The clients will register with the server.
- The server will exchange their details.
- Clients will attempt to "punch holes" through their NATs/firewalls by sending dummy messages to each other.
- Finally, they will send the specified test message.
- Check the console output to see if the messages were received (look for `[RECEIVED FROM PEER]` messages).

## Understanding Console Output

The console output provides detailed information about each step:

- **[SERVER]**: Server-side messages showing client registration and matchmaking.
- **[CLIENT-X]**: Client-side messages showing registration, peer discovery, hole punching attempts, and received messages.
- **[RECEIVED FROM PEER]**: Indicates a message was successfully received from the peer.
- **[RECEIVED]**: Indicates a message was received from another source.

If P2P fails (i.e., you don't see `[RECEIVED FROM PEER]` messages), check the output for:
- Timeout errors waiting for server.
- Incorrect IP addresses discovered.
- Firewall/NAT issues preventing UDP packets.

## Notes

- The server can handle multiple pairs of clients sequentially.
- All output is printed directly to the console.
- The client waits 30 seconds for peer info before timing out.
- After receiving peer info, the client sends 10 hole-punching packets followed by the test message.