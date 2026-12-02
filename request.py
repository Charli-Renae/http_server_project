class Request:
    header = {
        "method": "",
        "path": "",
        "version": "",
        "host": "",
        "content-type": "",
        "content-length": 0,
        "connection-type": ""
    }
    body = bytearray()
    def __init__(self, header_string, body, length=0, connection="close"):
        self.body = body
        line = header_string[0:header_string.find("\r\n")]
        if line.count(' ') != 2:
            raise SyntaxError("invalid request line")
        split = line.split() 
        self.header.update({"method": split[0], "path": split[1], "version": split[2]})
        self._set_host_(header_string)
        if self.header["method"] == "POST" or self.header["method"] == "PUT":
            self._set_content_type_(header_string)
            self.header["content-length"] = length
        self.header["connection-type"] = connection
    
    #constructor helper 
    def _set_host_(self, header_string):
        if "host" not in header_string.lower():
            raise SyntaxError("missing host header")
        start_index = header_string.lower().find("host")
        end_index = header_string.find("\r\n", start_index)
        line = header_string[start_index:end_index]
        self.header["host"] = line[line.find(":"):].strip()
    
    #constructor helper
    def _set_content_type_(self, header_string):
        if "content-type" not in header_string.lower():
            raise SyntaxError("missing content type")
        start_index = header_string.lower().find("content-type")
        end_index = header_string.find("\r\n", start_index)
        line = header_string[start_index:end_index]
        self.header["content-type"] = line[line.find(":")+1:].strip()

    #server is expected to pass length of body if POST or PUT 
    def _set_content_length_(self, header_string):
        if "content-length" not in header_string.lower():
            raise SyntaxError("missing content length")
        start_index = header_string.lower().find("content-length")
        end_index = header_string.find("\r\n", start_index)
        line = header_string[start_index:end_index]
        try:
            self.header["content-length"] = int(line[line.find(":"):].strip())
        except ValueError:
            raise SyntaxError("content length expects number")
    
    def getMethod(self):
        return self.header["method"]
    
    def getPath(self):
        return self.header["path"]

    def getVersion(self):
        return self.header["version"]

    def getHost(self):
        return self.header["host"]

    def getContentType(self):
        return self.header["content-type"]

    def getContentLength(self):
        return self.header["content-length"]

    def getConnectionType(self):
        return self.header["connection-type"]
    
    def getBody(self):
        return self.body
