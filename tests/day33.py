import logging
'''
logging.basicConfig(
    filename="run.log",
    level=logging.INFO,
    encoding="utf-8")
'''
logging.basicConfig(
    filename="run.log",                              #输出文件,把日志写到run.log文件，如果不写，日志默认打印到控制台
    level=logging.INFO,                              #最低日志级别
    encoding="utf-8",                                #文件编码
    format="%(asctime)s-%(levelname)s-%(message)s")  #日志格式，日志产生的时间，级别名称和实际传入日志的内容
try:
    open("不存在的.txt")
    #故意打开一个不存在的文件
except FileNotFoundError as e:
    #捕获异常，不让程序红屏崩溃
    #print("出错了：",e)
    logging.info("出错了的：%s",e)