import socket
import sys
from datetime import datetime

SERVER_IP = "0.0.0.0"
SERVER_PORT = 5000

def log(message):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"{timestamp} - [SERVER] {message}")

def main():
    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((SERVER_IP, SERVER_PORT))
        log(f"Listening on {SERVER_IP}:{SERVER_PORT}")
    except Exception as e:
        log(f"CRITICAL: Failed to bind server socket: {e}")
        return

    clients = []

    log("Server started. Waiting for clients...")

    while True:
        try:
            data, addr = sock.recvfrom(1024)
            try:
                message = data.decode('utf-8').strip()
            except UnicodeDecodeError:
                message = f"<binary data: {data.hex()}>"
            
            log(f"Received from {addr}: {message}")

            if message == "register":
                if addr not in clients:
                    clients.append(addr)
                    log(f"Registered new client: {addr}. Total clients waiting: {len(clients)}")
                else:
                    log(f"Client {addr} re-registered")

                # When two clients are registered, exchange their addresses
                if len(clients) >= 2:
                    c1 = clients.pop(0)
                    c2 = clients.pop(0)
                    
                    log(f"Matchmaking: {c1} <--> {c2}")

                    try:
                        # Send c2's info to c1
                        msg_to_c1 = f"{c2[0]}:{c2[1]}"
                        sock.sendto(msg_to_c1.encode(), c1)
                        log(f"Sent {msg_to_c1} to {c1}")

                        # Send c1's info to c2
                        msg_to_c2 = f"{c1[0]}:{c1[1]}"
                        sock.sendto(msg_to_c2.encode(), c2)
                        log(f"Sent {msg_to_c2} to {c2}")
                        
                        log("Peer exchange successful. Ready for next pair.")
                    except Exception as e:
                        log(f"ERROR: Failed to send peer info: {e}")
            else:
                log(f"Non-registration message from {addr}: {message}")

        except KeyboardInterrupt:
            log("Server stopping...")
            break
        except Exception as e:
            log(f"ERROR: Unexpected error: {e}")
    
    if sock:
        sock.close()
        log("Server closed.")

if __name__ == "__main__":
    main()