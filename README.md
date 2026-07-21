# DLD client

DLD 客户端的非正式实现.

# DLD 是什么
详见 [此处](https://github.com/yuroyumachi/DLD)

# QUICKSTART
依赖项已经保存在 requirements.txt 中.
请使用 `pip install -r requirements.txt` 安装
安装完成后, 请使用 `python main.py` 运行此软件

# 如何使用
使用 `python main.py` 成功运行此软件后,
会要求输入 DLD 网站的 URL
如果 DLD 网站正确无误,
会显示类似 `(DLD: files_fir/path) ` 的命令行提示符

## 可用命令
在命令行输入 `help` 查看所有可用命令
```
exit -退出 DLD client
show-source -显示当前目录的网页源代码
download -接受一个数字作为参数, 该数字将作为索引寻找当前目录下对应的项目.
    如果该项目是目录, 则递归下载所有内容; 如果是文件则仅下载对应文件
reload -重新加载当前目录的网页
ls -列出当前目录下的文件夹以及文件, 同时标出索引(以类似 `0) file_name` 的形式)
cd -接受一个数字作为参数, 该数字作为索引寻找当前目录下对应的项目.
    如果该项目是目录, 则切换当前目录到该项目; 如果是文件则输出错误信息.
debug -测试遗留, 无功能, 请忽略.
```
