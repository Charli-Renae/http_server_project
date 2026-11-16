import sys
import socket

HOST_URL = sys.argv[1]
PORT_NUM = sys.argv[2]
PROTOCOL = "HTTP/1.1"
LF = "\r\n"
CHAR_ENC = "ISO-8859-1"
MAX_MSG = 4096

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)	#create new socket with default parameters (family=AF_INET, type=SOCK_STREAM)
status = s.connect_ex((HOST_URL,int(PORT_NUM)))			#connect to remote address with return status 0 if success 
if status != 0: 				
	print("Socket failed to connect")	
	exit()
for i in range(2):
	line1 = "POST / " + PROTOCOL
	line2 = "Host: " + HOST_URL
	line3 = "Content-Length: 6"
	line4 = "Hello!"
	msg = line1 + LF + line2 + LF + line3 + LF + LF + line4

s.sendall(msg.encode(CHAR_ENC))				#send msg to socket, if return is 0, message fails to send and exits
 

print("Sending message to port " + PORT_NUM + LF + msg)

r = s.recv(4096)

print(r.decode(CHAR_ENC))

s.close()

#response = []
#while True:
#	bytes_recv = s.recv(MAX_MSG)
#	if not bytes_recv:
#		break
#	response.append(bytes_recv)
#response_bytes = b"".join(response)
#print(response_bytes.decode(CHAR_ENC))
