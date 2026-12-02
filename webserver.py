import sys
import socket
import threading
import time
from request import Request
from filemanager import FileManager
from datetime import datetime

PORT_NUM = 80
MAX_MSG = 4096
CHAR_ENC = "ISO-8859-1"
MAX_CLIENTS = 5
SERVER_NAME = "Charli_Web_Server"

def serverLog(address, request, status):
    now = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    msg = now + str(address) + str(request) + str(status)
    print(msg)

def hasHeader(buffer):
    delimiter = "\r\n\r\n"
    if buffer.decode(CHAR_ENC).find(delimiter) == -1:
        return False
    return True

def getHeader(msg):
    index = msg.find("\r\n\r\n")
    return msg[:index+4]

#returns integer in content length field. returns -1 on ValueError
def getContentLength(header_string):
    if "content-length" not in header_string.lower():
        return 0
    start_index = header_string.lower().find("content-length")
    end_index = header_string.find("\r\n", start_index)
    line = header_string[start_index:end_index]
    try: 
        length = int(line[line.find(":")+1:].strip())
        return length
    except ValueError:
        raise SyntaxError("content length expects number")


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
def readMessage(socket, buffer):
    #print("buffer contents on readMessage call:\n" + buffer.decode(CHAR_ENC))
    while not hasHeader(buffer):
        buffer.extend(socket.recv(MAX_MSG))
    decoded = buffer.decode(CHAR_ENC)
    header = getHeader(decoded)
    del buffer[:len(header)]
    length = getContentLength(header)
    body = bytearray()
    if length > 0:
        while length > len(buffer):
            buffer.extend(socket.recv(MAX_MSG))
        body = buffer[:length]
        del buffer[:length] 
    return Request(header, body, length)

#Build response to client based on Request req
#Reply Format:
#------------------------------------------------------
#[Version] [Code]
#Date: [DATE] [TIME]
#Server: [SERVER_NAME]
#Content-Type: [CONTENT_TYPE]
#Content-Length: [CONTENT_LENGTH]
#Connection: [open/close]
#
#[BODY]
#--------------------------------------------------------
def buildResponse(request, code, body, ctype):
    version = request.getVersion()
    now = datetime.now().strftime("%a, %d %b %C %T %Z")
    length = len(body)
    connection = request.getConnectionType()
    lines = []
    
    lines.append(version + " " + str(code))
    lines.append("Date: " + now)
    lines.append("Server: " + SERVER_NAME)
    lines.append("Content-Type: " + ctype)
    lines.append("Content-Length: " + str(length))
    lines.append("Connection: " + connection)

    msg = bytearray()
    lf = "\r\n"
    for line in lines:
        msg.extend(line.encode(CHAR_ENC))
        msg.extend(lf.encode(CHAR_ENC))
    msg.extend(body)
    return msg


#clients function
def clientThread(clientSocket):
    buffer = bytearray()
    
    while True:
        request = readMessage(clientSocket, buffer)
        code = 404
        response_body = bytearray()
        match request.getMethod():
            case "GET":
                code = manager.get(request.getPath(), response_body)
            case "POST":
                code = manager.post(request.getPath(), request.getBody())
            case "PUT":
                code = manager.put(request.getPath(), request.getBody())
        serverLog(socket.gethostname() + PORT_NUM, request.header, code)

        print(request.body)
        response = buildResponse(request, code, response_body, request.getContentType())
        clientSocket.sendall(response)

if len(sys.argv) > 1:
    PORT_NUM = sys.argv[1]
manager = FileManager()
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