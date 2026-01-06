import socket
import sys
from datetime import datetime
import os

def scan_port(target, port):
    """
    Attempts to connect to a specific port on the target host.
    Returns True if port is open, False otherwise.
    """
    try:
        # Create a socket object
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # Set timeout to 1 second to avoid waiting too long
        sock.settimeout(1)
        
        # Attempt to connect to the port
        result = sock.connect_ex((target, port))
        
        # Close the socket
        sock.close()
        
        # If result is 0, the port is open
        return result == 0
    
    except socket.gaierror:
        print("Hostname could not be resolved")
        return False
    except socket.error:
        print("Could not connect to server")
        return False

def get_gemini_explanation(open_ports):
    """
    Uses Google Gemini API to explain what services might be running on open ports.
    """
    try:
        import google.generativeai as genai
        
        # Configure Gemini API (you need to set your API key)
        api_key = os.environ.get('GEMINI_API_KEY')
        if not api_key:
            print("\nNote: Set GEMINI_API_KEY environment variable to get AI explanations")
            return None
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        
        # Create prompt for Gemini
        prompt = f"""I scanned a system and found the following open ports: {open_ports}

Please explain:
1. What common services typically run on these ports
2. What each service is used for
3. Any security considerations for these open ports

Keep the explanation concise and practical."""
        
        print("\n" + "=" * 50)
        print("AI Analysis of Open Ports:")
        print("=" * 50)
        
        # Generate explanation
        response = model.generate_content(prompt)
        print(response.text)
        
        return response.text
        
    except ImportError:
        print("\nTo enable AI explanations, install: pip install google-generativeai")
        return None
    except Exception as e:
        print(f"\nCould not generate AI explanation: {e}")
        return None

def scan_ports(target, start_port=1, end_port=1024, use_ai=True):
    """
    Scans a range of ports on the target host.
    Optionally uses Gemini AI to explain the findings.
    """
    print("-" * 50)
    print(f"Scanning target: {target}")
    print(f"Time started: {datetime.now()}")
    print("-" * 50)
    
    try:
        # Get the IP address of the target
        target_ip = socket.gethostbyname(target)
        print(f"Resolved IP: {target_ip}\n")
        
        open_ports = []
        
        # Scan each port in the range
        for port in range(start_port, end_port + 1):
            if scan_port(target_ip, port):
                print(f"Port {port}: OPEN")
                open_ports.append(port)
        
        print("\n" + "-" * 50)
        print(f"Scan completed at: {datetime.now()}")
        print(f"Total open ports found: {len(open_ports)}")
        
        if open_ports:
            print(f"Open ports: {open_ports}")
            
            # Get AI explanation if enabled and ports were found
            if use_ai and len(open_ports) > 0:
                get_gemini_explanation(open_ports)
        else:
            print("No open ports found in the scanned range.")
        
    except KeyboardInterrupt:
        print("\n\nScan interrupted by user")
        sys.exit()
    except socket.gaierror:
        print("\nHostname could not be resolved")
        sys.exit()

# Example usage
if __name__ == "__main__":
    # Scan localhost on common ports (1-100)
    # WARNING: Only scan hosts you own or have permission to scan
    target_host = "127.0.0.1"  # localhost
    
    # Set use_ai=False to disable AI explanations
    scan_ports(target_host, 1, 100, use_ai=True)