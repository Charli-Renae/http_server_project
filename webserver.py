import sys
import socket
import threading
import time
from datetime import datetime

PORT_NUM = 80
MAX_MSG = 4096
CHAR_ENC = "ISO-8859-1"
MAX_CLIENTS = 5

def serverLog(address, request, status):
    now = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    msg = now + str(address) + str(request) + str(status)
    print(msg)

#returns dictionary containing request method, path, and version
def getRequest(header):
    line = header[0:header.find("\r\n")]
    if line.count(' ') != 2:
            raise SyntaxError("invalid header")
            return null
    splitLine = line.split()
    request = {
        "method": splitLine[0],
        "path": splitLine[1],
        "version": splitLine[2] 
    }
    return request

#returns integer in content length field. returns -1 on ValueError
def getContentLength(header):
    start = header.find("Content-Length")
    line = header[start:header.find("\r\n", start)]
    try: 
        length = int(line[line.find(":"):])
        return length
    except ValueError:
        return -1
    
#clients function
def clientThread(clientSocket):
    #read until "\r\n\r\n" or read content length header
    #read set ammount from socket into buffer
    #if buffer doesnt contain "\r\n\r\n", keep reading until it does
    #set index of first "\r\n\r\n" to k and read buffer[0-k] as header
    #remove buffer[0-k]
    #find Content-Length header line and set message length to l
    #if buffer.size < l, continue reading from socket until buffer.size > l
    #read l bytes of buffer into msg and remove bytes from buffer
    #do not clear buffer as it may contain data for next message
    #process request and loop once finished
    buffer = bytearray()
    while True:
        code = 500
        buffer.extend(clientSocket.recv(MAX_MSG))       #WHAT IF RECV READS TWO REQUESTS INTO BUFFER(recv will block)
        r = buffer.decode(CHAR_ENC)
        index = r.find("\r\n\r\n")
        if index == -1:
            continue
        header = r[:index+4]
        del buffer[:index+4]
        try:
            request = getRequest(header)
        except SyntaxError:
            code = 400
        length = 0
        msg = ""
        if (
            request["method"] == "POST"
            or request["method"] == "PUT"
        ):
            length = getContentLength(header)
            if length == -1:
                code = 400
            else:
                while length < len(buffer):
                    print(str(length) + " " + str(len(buffer)))
                    buffer.extend(clientSocket.recv(MAX_MSG))
            msg = buffer[:length].decode(CHAR_ENC)
            del buffer[:length]
        serverLog(socket.gethostname() + PORT_NUM, request, code)
        print(msg)


if len(sys.argv) > 1:
    PORT_NUM = sys.argv[1]

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((socket.gethostname(),int(PORT_NUM)))
print(socket.gethostname())
print("Listening on port 8080")
s.listen(MAX_CLIENTS)



#insert multithreading
threads = []
while True:
    (clientSocket, address) = s.accept()
    t = threading.Thread(target=clientThread, args=(clientSocket,))
    threads.append(t)
    t.start()
#threads eventually need to join

s.close()