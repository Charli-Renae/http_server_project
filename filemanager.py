from pathlib import Path
import re
class FileManager:
    FILENAME_REGEX = re.compile(r"^[a-zA-Z0-9._][a-zA-Z0-9._-]{0,254}$")

    def __init__(self, root="./server_files"):
        self.root = Path(root).resolve() 
        if not self.root.is_dir():
            self.root.mkdir()
    
    def _create_file_(self, path, body, replace=False):
        if self._is_folder_path_(path): 
            raise IsADirectoryError("operation doesn't work on directories")   

        path = path.lstrip("/")
        new_path = (self.root / path).resolve()

        if not self._is_in_root_(new_path):
            raise PermissionError("path not in server root")
        relative = new_path.relative_to(self.root)
        for name in relative.parts:
            if not self._is_valid_name_(name):
                raise ValueError("filename not allowed")
        if new_path.is_dir():
            raise IsADirectoryError("directory with this name already exists")
        if not replace and self._path_already_exists_(new_path):
            raise FileExistsError("file already exists")

        new_path.parent.mkdir(parents=True, exist_ok=True)
        mode = 'wb' if replace else 'xb'
        with open(new_path, mode) as file:
            file.write(body)
        


        

    #GET method
    # return file or folder listing

    #HEAD method
    # return only file headers

    #POST method      
    # create new file and necessary parent folders
    #   createfile(path, body, replace=False)   *Catch any errors raised from createfile and return as codes
    # return code on success or failure
    def post(self, path, body):
        try:
            self._create_file_(path, body)
        except IsADirectoryError:
            return 400
        except PermissionError:
            return 403
        except ValueError:
            return 400
        except IsADirectoryError:
            return 400
        except FileExistsError:
            return 409
        return 200
    #PUT method
    # create the file or replace it if it already exists
    #   createfile(path, body, replace=True)    *Catch any errors raised from createFile and return as codes
    #return code on create or replaced

    #DELETE method
    # remove file

    def _is_in_root_(self, path):
        return path.is_relative_to(self.root)
        
    #invalid characters for all names: ' ', '\', '*', '?', '&', '$' '!', '(', ')', '#'
    # also no starting with '-' and max 255 characters
    def _is_valid_name_(self, name):
        return name not in {".", ".."} and bool(self.FILENAME_REGEX.fullmatch(name))
    
    def _path_already_exists_(self, path):
        return path.exists()

    def _is_folder_path_(self, path):
        return path.endswith('/')