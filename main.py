import requests
import bs4
import furl
import os
from sys import exit
from typing import Callable, Any
from enum import Enum

class FileType(Enum):
    FOLDER = 0
    FILE = 1

def command_split(cmd: str)-> list[str]:
    """
    根据空白字符切割字符串
    同时双引号包裹的部分原封不动(不包括双引号)
    """
    result: list[str] = []
    current: list[str] = []
    quoted: bool = False
    for ch in cmd:
        if quoted:
            if ch == "\"":
                quoted = False
            else:
                current.append(ch)

        elif ch.isspace():
            result.append("".join(current))
            current.clear()

        elif ch == "\"":
            quoted = True

        else:
            current.append(ch)

    if current:
        result.append("".join(current))

    return result

class DLDClient:
    def __init__(self)-> None:
        print("DLD DownLoaDer v1.0")
        self.url = input("请输入目标 DLD 站点> ")
        # self.url = "192.168.1.15:8008"

        parsed = furl.furl(self.url)
        if not parsed.scheme:
            self.url = "http://" + self.url
            parsed = furl.furl(self.url)
            print(parsed.url)
            parsed.add()
        elif parsed.scheme not in ("http", "https"):
            print(f"unsupported url scheme {parsed.scheme}")

        self.current_dir = "files_dir"
        self.reload()

        self.available_commands: dict[str, Callable[[list[str]], Any]] = {
            "exit": lambda _: exit(),
            "show-source": lambda _: self.show_source(),
            "download": self.do_download,
            "reload": lambda _: self.reload(),
            "ls": self.do_ls,
            "cd": self.do_cd,
            "debug": lambda _: None
        }

    def get_file_list(self, text: str)-> list[tuple[FileType, str]]:
        """
        获取文件列表
        """
        result: list[tuple[FileType, str]] = []

        soup = bs4.BeautifulSoup(text, "html.parser")
        files = soup.pre
        
        if files == None:
            return []
        
        for folder_form in files.find_all("form"):
            folder = folder_form.find_all(None, attrs={"name": "dirlast"})[0].attrs["value"]
            result.append((FileType.FOLDER, str(folder)))
        for file in files.find_all("a"):
            result.append((FileType.FILE, str(file.contents[0])))

        return result
    
    def do_ls(self, args: list[str])-> None:
        """
        列出当前文件夹下的所有文件
        usage: ls
        """
        k = 0
        files = self.get_file_list(self.res.text)
        for file_type, file in files:
            if file != "":
                print(f"{k}) {file}")
            k += 1

    def load(self, folder: str)-> requests.Response:
        return requests.post(self.url, data={"dirlast": folder})

    def reload(self)-> None:
        """
        重新获取当前目录的内容
        """
        self.res = self.load(self.current_dir)

    def show_source(self)-> None:
        """
        打印当前目录的网页源代码
        """
        print(self.res.text)

    def do_cd(self, args: list[str])-> None:
        """
        切换文件夹
        usage: cd <index: int>
        """
        if len(args) < 2:
            print(f"cd needs more arguments.")
            return
        
        files = self.get_file_list(self.res.text)
        index = int(args[1])
        
        if index >= len(files):
            print(f"index {index} is too big")
            return
        
        if files[index][0] != FileType.FOLDER:
            print(f"\"{files[index][1]}\" is not a folder.")
            return
        
        self.current_dir = files[index][1]
        self.reload()

    def download_file(self, file_name: str, from_dir: str | None = None, out_dir: str | None = None)-> None:
        """
        下载单个文件
        """
        if from_dir == None:
            from_dir = self.current_dir
        if out_dir == None:
            out_dir = "output"
        file_url = f"{self.url}/{from_dir}/{file_name}"
        res = requests.get(file_url, stream=True)

        if res.status_code == 200:
            with open(f"{out_dir}/{file_name}", mode="wb") as file:
                animation = ["\\", "-", "/", "|"]
                k = 0
                for data in res.iter_content(chunk_size=30000):
                    file.write(data)
                    print(f"\r{animation[k]} - downloading", end = "")
                    k = (k + 1) % 4
                print("\ndone.")

    def download_folder(self, folder_name: str)-> None:
        """
        下载文件夹, 同时递归下载文件夹下的子文件夹
        """
        reponse = self.load(folder_name)
        os.makedirs(folder_name, exist_ok=True)
        skip_existing_file: bool = False
        for file_type, file_name in self.get_file_list(reponse.text)[1:]:
            if not file_name:
                continue
            if file_type == FileType.FOLDER:
                self.download_folder(file_name)
            elif file_type == FileType.FILE:
                if not os.path.exists(os.path.join(folder_name, file_name)):
                    self.download_file(file_name, folder_name, folder_name)
                    continue

                if skip_existing_file:
                    continue

                print(f"file \"{file_name}\" exists, skip?")
                answer = input("(y: skip, n: not skip, a: skip all existing file) ")
                if answer[0].lower() == "y":
                    print(1)
                    continue
                elif answer[0].lower() == "a":
                    print(1)
                    skip_existing_file = True
                    continue

    def do_download(self, args: list[str])-> None:
        """
        下载文件或是文件夹
        usage: download <index: int>
        """
        if len(args) < 2:
            print(f"download needs more arguments.")
            return
        
        files = self.get_file_list(self.res.text)
        index = int(args[1])

        if index >= len(files):
            print(f"index {index} is too big")
            return
        
        file_type, file_name = files[index]
        if file_type == FileType.FILE:
            self.download_file(file_name)
        elif file_type == FileType.FOLDER:
            self.download_folder(file_name)

    def do_cmd(self, args: list[str])-> None:
        """
        执行命令
        命令在 self.available_commands 处定义
        """
        operation = args[0]
        if operation == "help":
            print("available commands:")
            for command in self.available_commands:
                print(f"\t{command}")
        elif operation in self.available_commands:
            self.available_commands[operation](args)
        else:
            print(f"command \"{operation}\" not available.")

    def mainloop(self)-> None:
        while 1:
            command = input(f"(DLD: {self.current_dir}) ")
            self.do_cmd(command_split(command))

if __name__ == "__main__":
    client = DLDClient()
    client.mainloop()
