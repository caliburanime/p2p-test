import socket
import threading
import time
import argparse
import sys
from datetime import datetime

def log(message, client_id):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"{timestamp} - [CLIENT-{client_id}] {message}")

def listen(sock, stop_event, peer_addr, client_id):
    """Listen for incoming messages and log them"""
    log("Listener thread started.", client_id)
    while not stop_event.is_set():
        try:
            data, addr = sock.recvfrom(1024)
            try:
                message = data.decode()
            except UnicodeDecodeError:
                message = f"<binary data: {data.hex()}>"
            
            # Log messages from peer prominently
            if addr == peer_addr:
                log(f"[RECEIVED FROM PEER] '{message}' from {addr}", client_id)
            else:
                log(f"[RECEIVED] '{message}' from {addr}", client_id)
        except socket.timeout:
            continue
        except Exception as e:
            if not stop_event.is_set():
                log(f"ERROR: Error in listener: {e}", client_id)
            break
    log("Listener thread stopped.", client_id)

def main():
    parser = argparse.ArgumentParser(description="P2P UDP Hole Punching Client")
    parser.add_argument("--server-ip", required=True, help="Rendezvous Server IP")
    parser.add_argument("--server-port", type=int, default=5000, help="Rendezvous Server Port")
    parser.add_argument("--message", default="HELLO FROM PEER", help="Message to send to peer")
    parser.add_argument("--client-id", default="1", help="Client ID for logging purposes")
    args = parser.parse_args()

    client_id = args.client_id
    SERVER_IP = args.server_ip
    SERVER_PORT = args.server_port
    
    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("", 0))  # bind to random local port
        sock.settimeout(1.0)
        
        local_port = sock.getsockname()[1]
        log(f"Client started on local port {local_port}", client_id)
        
        # Step 1: Register with rendezvous server
        log(f"Registering with server at {SERVER_IP}:{SERVER_PORT}...", client_id)
        try:
            sock.sendto(b"register", (SERVER_IP, SERVER_PORT))
        except Exception as e:
            log(f"CRITICAL: Failed to send registration: {e}", client_id)
            return

        # Step 2: Wait for peer info from server
        log("Waiting for peer info from server...", client_id)
        peer_addr = None
        start_time = time.time()
        
        while time.time() - start_time < 30:  # 30 second timeout
            try:
                data, addr = sock.recvfrom(1024)
                
                # Only process messages from the server
                if addr == (SERVER_IP, SERVER_PORT):
                    try:
                        peer_info = data.decode().strip()
                        log(f"Received peer info from server: {peer_info}", client_id)
                        
                        # Parse peer address
                        peer_ip, peer_port = peer_info.split(":")
                        peer_port = int(peer_port)
                        peer_addr = (peer_ip, peer_port)
                        log(f"Peer discovered at {peer_ip}:{peer_port}", client_id)
                        break
                    except (ValueError, UnicodeDecodeError) as e:
                        log(f"ERROR: Invalid peer info format: {peer_info} - {e}", client_id)
                else:
                    # Ignore messages from other sources while waiting for server
                    pass
                    
            except socket.timeout:
                continue
            except Exception as e:
                log(f"ERROR: Error while waiting for peer info: {e}", client_id)
        
        if not peer_addr:
            log("ERROR: Timed out waiting for peer info from server. Exiting.", client_id)
            return

        # Step 3: Start listener thread to receive messages
        stop_event = threading.Event()
        listener_thread = threading.Thread(
            target=listen, 
            args=(sock, stop_event, peer_addr, client_id), 
            daemon=True
        )
        listener_thread.start()
        
        # Small delay to ensure listener is ready
        time.sleep(0.2)

        # Step 4: UDP hole punching - send packets to open NAT/firewall
        log("Starting UDP hole punching (sending 10 packets)...", client_id)
        for i in range(10):
            msg = f"punch_{i}"
            try:
                sock.sendto(msg.encode(), peer_addr)
            except Exception as e:
                log(f"ERROR: Failed to send hole punch packet: {e}", client_id)
            time.sleep(0.5)

        # Step 5: Send actual test message
        log(f"Sending test message: '{args.message}' to {peer_addr}", client_id)
        try:
            sock.sendto(args.message.encode(), peer_addr)
            log("Test message sent successfully.", client_id)
        except Exception as e:
            log(f"ERROR: Failed to send test message: {e}", client_id)

        # Step 6: Keep listening for responses
        log("Listening for peer responses for 10 seconds...", client_id)
        time.sleep(10)
        
        # Cleanup
        log("Shutting down...", client_id)
        stop_event.set()
        listener_thread.join(timeout=2)
        log("Client finished.", client_id)
        
    except KeyboardInterrupt:
        log("Client interrupted by user.", client_id)
    except Exception as e:
        log(f"ERROR: Unexpected error: {e}", client_id)
    finally:
        if sock:
            sock.close()
            log("Socket closed.", client_id)

if __name__ == "__main__":
    main()