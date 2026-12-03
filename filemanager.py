from pathlib import Path
import re

class FileManager:
    fileType = {
        ".html": "text/html",
        ".txt": "text/plain",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".json": "application/json"
    }
    FILENAME_REGEX = re.compile(r"^[a-zA-Z0-9._][a-zA-Z0-9._-]{0,254}$")
    CHAR_ENC = "ISO-8859-1"
    DEFAULT_ROOT = Path(__file__).resolve().parent / "server_files"

    def __init__(self, root=DEFAULT_ROOT):
        self.root = Path(root).resolve() 
        if not self.root.is_dir():
            self.root.mkdir() 
        self.private = (self.root / "private")
        self.private.mkdir(exist_ok=True)
    
    def _create_file_(self, path, body, replace=False):
        if self._is_folder_path_(path): 
            raise IsADirectoryError("operation doesn't work on directories")   

        path = path.lstrip("/")
        new_path = (self.root / path).resolve()
        
        if not self._is_in_root_(new_path):
            raise PermissionError("path not in server root")
        if self._is_in_private_(new_path):
            raise PermissionError("cannot access 'private' directory")
        relative = new_path.relative_to(self.root)
        for name in relative.parts:
            if not self._is_valid_name_(name):
                raise ValueError("filename not allowed")
        if new_path.is_dir():
            raise IsADirectoryError("directory with this name already exists")
        overwrite = False
        if self._path_already_exists_(new_path):
            if not replace:
                raise FileExistsError("file already exists")
            else: overwrite = True
        new_path.parent.mkdir(parents=True, exist_ok=True)
        mode = 'wb' if replace else 'xb'
        with open(new_path, mode) as file:
            file.write(body)
        if overwrite: return "overwrite"
        else: return "create"

    def _read_file_(self, path, body):
        path = path.lstrip("/")
        full_path = (self.root / path).resolve()
        if not self._is_in_root_(full_path):
            raise PermissionError("path not in server root")
        if self._is_in_private_(full_path):
            raise PermissionError("cannot access 'private' directory")
        if not self._path_already_exists_(full_path):
            raise FileNotFoundError("file not found")
        if full_path.is_dir():
            for child in full_path.iterdir():
                line = child.name
                if child.is_dir(): line += "/"
                line += "\r\f"
                body.extend(line.encode(self.CHAR_ENC)) 
        else:
            with open(full_path, 'rb') as file:
                body.extend(file.read())
        return body

    def _delete_file_(self, path):
        path = path.lstrip("/")
        full_path = (self.root / path).resolve()
        if not self._is_in_root_(full_path):
            raise PermissionError("path not in server root")
        if self._is_in_private_(full_path):
            raise PermissionError("cannot access 'private' directory")
        if not self._path_already_exists_(full_path):
            raise FileNotFoundError("file not found")
        if full_path.is_dir():
            raise IsADirectoryError("directory with this name already exists")
        full_path.unlink(missing_ok=True)

    #GET method
    # return file or folder listing
    def get(self, path, body):
        try:
            self._read_file_(path, body)
            return 200
        except PermissionError as error: return 403, str(error)
        except FileNotFoundError as error: return 404, str(error)

    
    #POST method      
    # create new file and necessary parent folders
    #   createfile(path, body, replace=False)   *Catch any errors raised from createfile and return as codes
    # return code on success or failure
    def post(self, path, body): 
        try:
            self._create_file_(path, body)
            return 201
        except IsADirectoryError as error: return 400, str(error)
        except PermissionError as error: return 403, str(error)
        except ValueError as error: return 400, str(error)
        except FileExistsError as error: return 409, str(error)
    

    #PUT method
    # create the file or replace it if it already exists
    #   createfile(path, body, replace=True)    *Catch any errors raised from createFile and return as codes
    #return code on create or replaced
    def put(self, path, body):
        
        try:
            if self._create_file_(path, body, replace=True) == "overwrite":
                return 200
            else: return 201
        except PermissionError as error: return 403, str(error)
        except ValueError as error: return 400, str(error)
        except IsADirectoryError as error: return 400, str(error)
        except FileExistsError as error: return 409, str(error)
        
    #DELETE method
    # remove file
    def delete(self, path):
        try:
            self._delete_file_(path)
            return 200
        except PermissionError as error: return 403, str(error)
        except FileNotFoundError as error: return 404, str(error)
        except IsADirectoryError as error: return 400, str(error)

    def getFileType(self, path):
        path = path.lstrip("/")
        full_path = (self.root / path).resolve()    #probably not necessary but whatever
        try:
            return self.fileType[full_path.suffix]
        except KeyError:
            return "application/octet-stream"       #return if file extension not in dict

    def _is_in_root_(self, path):
        return path.is_relative_to(self.root)
    
    def _is_in_private_(self,path):
        return path.is_relative_to(self.private)
        
    #invalid characters for all names: ' ', '\', '*', '?', '&', '$' '!', '(', ')', '#'
    # also no starting with '-' and max 255 characters
    def _is_valid_name_(self, name):
        return name not in {".", ".."} and bool(self.FILENAME_REGEX.fullmatch(name))
    
    def _path_already_exists_(self, path):
        return path.exists()

    def _is_folder_path_(self, path):
        return path.endswith('/')