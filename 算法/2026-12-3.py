"""
实验题目1：十进制数转换成二进制
具体要求：
利用除 2 取余法将十进制数转换成二进制
1.1.1 原理分析
把十进制数不断除以2，每次记下余数，余数为0和1，一直除到商为0为止，再将记下来的余数倒过来排序即为二进制数。
"""
import random

# num = int(input('输入一个数字：'))
#
# num_1_0 = ''
# while num > 0:
#     yu = num % 2
#     num = num // 2
#     num_1_0 = str(yu) + num_1_0
#
# print(f'该数的二进制数为：{num_1_0}')


"""
实验题目2：用户经历闰年的统计
具体要求:
用户经历闰年的统计：（1）用户输入出生的年份；（2）程序计算假设用户活到90岁时需经历多少个闰年。
1.2.1 原理分析
满足闰年的两种条件：1、能被 4 整除，但不能被 100 整除。2、能被 400 整除。
统计值的范围：用户的出生年份上加90，例如出生年份为2005，那么统计2005-2095之间经历了多少个闰年。
记录闰年：经历1次记1次，累加即可得经历多少个闰年。
"""
#
# birthday_year = int(input('请输入出生的年份：').strip())
# leap_year_num = 0
# for year in range(birthday_year, birthday_year+90 + 1):
#     if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0:
#         leap_year_num += 1
#
# print(f'你活到90岁时会经历{leap_year_num}个闰年')


"""
实验题目 3：判断一个数是否为素数，并验证哥德巴赫猜想
具体要求：
写一个方法判断一个数是否为素数，返回布尔值。利用该方法验证哥德巴赫猜想：任意一个不小于 3 的偶数可以拆成两素数之和。验证范围为 3-100。
"""

# def isprime(num):
#     if num < 2:
#         return False
#     for i in range(2, num):
#         if num % i == 0:
#             return False
#     return True
#
# status = True
#
# for i in range(4,101):
#     status =False
#     # 保留偶数
#     if i % 2 != 0:
#         continue
#     #找j + i-j == i
#     for j in range(1,i):
#         # 保留素数
#         if not isprime(j):
#             continue
#         if not isprime(i-j):
#             continue
#         if j + (i-j) == i:
#             print(f'{i}={j}+{i-j}')
#             status = True
#             break
#
#
# if status:
#     print("哥德巴赫猜想正确")
# else:
#     print("哥德巴赫猜想错误")

"""
实验题目 1：估计绳子的长度变化
具体要求：
设有一条绳子，长 2000 m，每天剪去 1/3，计算多少天后长度变为 1 cm。
"""
# ROPE_LENGTH = 200000
# date = 0
# while ROPE_LENGTH > 1:
#     ROPE_LENGTH = ROPE_LENGTH * (2.0/3)
#     date += 1
#
# print(f'{date}天后长度变为 1 cm')


"""
实验题目 2：随机数模拟色子投掷次数
具体要求：
利用随机数模拟投掷色子 500 次，输出各个数的出现次数。
"""
# one = 0
# two = 0
# three = 0
# four = 0
# five = 0
# six = 0
#
# for i in range(1,501):
#     num = random.randint(1,6)
#     match num:
#         case 1:
#             one += 1
#         case 2:
#             two += 1
#         case 3:
#             three += 1
#         case 4:
#             four += 1
#         case 5:
#             five += 1
#         case 6:
#             six += 1
# print(f"1出现了{one}次\n2出现了{two}次\n3出现了{three}次\n4出现了{four}次\n5出现了{five}次\n6出现了{six}次")


"""
实验题目 3：学生管理程序实现
具体要求：
编写一个学生类 student，包含的属性有学号、姓名、性别、年龄等，将所有学生存储在一个数组中，
编写学生管理程序实现如下操作： 
（1）增加一个学生； 
（2）根据学号删除某个学生； 
（3）将所有学生年龄增加一岁； 
（4）按数组中顺序显示所有学生信息； 
（5）将所有学生按姓名排序输出。
"""

# class Student:
#     def __init__(self, name, age,gender,stu_id):
#         self.name = name
#         self.age = age
#         self.gender = gender
#         self.stu_id = stu_id
#
#     def __str__(self):
#         return f"姓名：{self.name}｜年龄：{self.age}｜性别： {self.gender}｜学号：{self.stu_id}"
#
# def if_not_students(students:list[Student])-> None:
#     if not students:
#         print("当前没有任何学生信息！请先添加学生！\n")
#         return
#
# def add_student(students:list[Student])-> None:
#
#     # 避免学号重复
#     stu_id = 0
#     flag =True
#     while flag:
#         is_duplicate = False
#         stu_id = int(input("输入你的学号："))
#         for student in students:
#             if student.stu_id == stu_id:
#                 print("你输入的学号与数据库中的学号相同，请重新输入！")
#                 is_duplicate = True
#                 break
#         if not is_duplicate:
#             flag = False
#
#
#     name = input("输入你的姓名：")
#     age = int(input("输入你的年龄："))
#     gender = input("输入你的性别：")
#
#     student = Student(name, age, gender, stu_id)
#     students.append(student)
#     print("学生信息创建成功！\n")
#     print(f'学生信息如下：\n姓名：{name}\n学号：{stu_id}\n年龄：{age}\n性别：{gender}\n')
#
#
#
# def delete_student(students:list[Student])-> None:
#     delete_id = int(input("输入你要删除学生的学号："))
#
#     # 当students列表为空时，代码根本不会进入 for 循环
#     for student in students:
#         if student.stu_id == delete_id:
#             students.remove(student)
#             print(f"学号为{student.stu_id}的学生已删除！\n")
#             break
#     # 当if下没找到要删除学生的学号
#     else:
#         print("数据库里没有你要删除的学生！\n")
#
# def add_age_for_student(students:list[Student])-> None:
#     if_not_students(students)
#
#     for student in students:
#         student.age += 1
#
#     if students:
#         print("已给所有学生的年龄均加了1岁！\n")
#
# def show_all_students(students:list[Student])-> None:
#     if_not_students(students)
#
#     for student in students:
#         print(student)
#     print("所有学生的信息展示完毕！\n")
#
# def show_sorted_by_name(students:list[Student])-> None:
#     if_not_students(students)
#
#     sorted_students = sorted(students,key=lambda student: student.name)
#
#     print("\n---- 所有学生信息（按姓名排序） ----")
#     for student in sorted_students:
#         print(student)
#     print("所有学生的信息(按姓名排序)展示完毕！")
#     print("---" * 8+'\n')
#
# def main():
#     students = []
#     while True:
#         print("---------欢迎使用学生管理系统V1.0---------")
#         print("---------请在键盘上输入0-5之间的数字进行操作---------")
#         print("0：退出系统\n1：增加一个学生\n2：删除某个学生\n"
#               "3：将所有学生年龄增加一岁\n4：显示所有学生信息\n5：显示所有学生信息(按姓名排序)")
#         print("---------------------------------------")
#
#         num = input("请输入：")
#         match num:
#             case "0":
#                 break
#
#             case "1":
#                 add_student(students)
#
#             case "2":
#                 delete_student(students)
#
#             case "3":
#                 add_age_for_student(students)
#
#             case "4":
#                 show_all_students(students)
#
#             case "5":
#                 show_sorted_by_name(students)
#
#             case _:
#                 print("无效输入！请输入0-5之间数字")
#                 print('\n')
#
# if __name__ == "__main__":
#     main()


"""
实验题目 1：扑克牌的洗牌算法实现
具体要求：
编写一个程序实现扑克牌的洗牌算法。将 52 张牌（不包括大、小王）按东、南、西、北分发。
每张牌用一个对象代表，其属性包括牌的类型、大小序号、名称。例如，黑头 A 的牌型为 S，序号为 13（在 K 之后），名称为 A。
比较牌大小时按序号比较大小（2 的序号最小、A 最大），显示牌时将按牌型、名称显示。
"""
# import random
#
# class Card:
#     def __init__(self,style,size,name):
#         self.style = style
#         self.size = size
#         self.name = name
#
#     # 显示具体牌，如"SA"
#     def show(self)->str:
#         return self.style + self.name
#
#     # 判断牌大小
#     def big_than_this_one(self,other)->bool:
#         if self.size > other.size:
#             return True
#         else:
#             return False
#
# # 生成4*13=52张不同花色的牌
# def make_card()->list[Card]:
#     styles=['S','H','M','F'] #S：黑桃、H：红桃、M：梅花、F：方块
#     names=['2','3','4','5','6','7','8','9','10','J','Q','K','A']  #名称
#     deck = [] #存52张牌
#     for i in styles:
#         for j in range(len(names)):
#             size = j + 1
#             name = names[j]
#             # 实例化一张牌
#             card = Card(i,size,name)
#             # 追加进牌列表
#             deck.append(card)
#
#     return deck
#
# # 洗牌
# def shuffle_card(deck:list[Card])->list[Card]:
#     # 从最后一张牌开始，往前一张张交换位置
#     for i in range(len(deck)-1,0,-1):
#         # 随机挑一个前面（包括自己）的位置 i
#         j = random.randint(0,i)
#         # 交换当前牌与随机选的牌位置
#         temp = deck[j]
#         deck[j] = deck[i]
#         deck[i] = temp
#
#     return deck
#
# # 展示各个位置的13张牌
# def show_cards(deck:list[Card])->None:
#     for i in deck:
#         print(i.show(),end=' ')
#     else:
#         print('\n')
#
#
# # 展示牌信息
# def deal_card(deck:list[Card])->None:
#     # 存东南西北的各13张牌
#     east = []
#     west = []
#     north = []
#     south = []
#
#     # i从0-51，给东南西北位置按顺序发牌
#     for i in range(len(deck)):
#         match i % 4:
#             case 0:
#                 east.append(deck[i])
#
#             case 1:
#                 south.append(deck[i])
#
#             case 2:
#                 west.append(deck[i])
#
#             case 3:
#                 north.append(deck[i])
#
#     print('东家的牌:',end=' ')
#     show_cards(east)
#     print('南家的牌:',end=' ')
#     show_cards(south)
#     print('西家的牌:',end=' ')
#     show_cards(west)
#     print('北家的牌:',end=' ')
#     show_cards(north)
#
# def main():
#     # 造牌
#     my_deck = make_card()
#
#     # 洗牌
#     shuffled = shuffle_card(my_deck)
#
#     # 显示牌
#     deal_card(shuffled)
#
#     # 比较牌大小
#     card1 = Card('H',13,'A')
#     card2 = Card('H',1,'2')
#
#     if card2.big_than_this_one(card1):
#         print(f'{card2.show()}比{card1.show()}大')
#     else:
#         print(f'{card2.show()}比{card1.show()}小')
#
# if __name__ == '__main__':
#     main()

"""
实验题目 2：编写一个复数类，进行复数的加/减/乘/求模运算
具体要求：
编写一个复数类，能进行复数的加、减、乘和求模运算，
其中，加、减、乘运算提供了两种形式，一种是对象方法，将当前复数与参数中的复数进行运算，返回一个新的复数对象，
另一种是静态方法，将两个参数代表的复数进行运算。
另外设计 toString () 描述复数对象，通过实际数据测试类的设计。
"""

# class Plural:
#     def __init__(self,real:float,imag:float)->None:
#         self.real = real
#         self.imag = imag
#
#     # 对象方法
#     # 加
#     def add(self,other_plural:'Plural')->complex:
#         r = self.real + other_plural.real
#         i = self.imag + other_plural.imag
#         z = complex(r,i)
#         return z
#
#     # 减
#     def sub(self,other_plural:'Plural')->complex:
#         r = self.real - other_plural.real
#         i = self.imag - other_plural.imag
#         z = complex(r,i)
#         return z
#
#     # 乘
#     def mul(self,other_plural:'Plural')->complex:
#         r = self.real * other_plural.real - self.imag * other_plural.imag
#         i = self.real * other_plural.imag + self.imag * other_plural.real
#         z = complex(r,i)
#         return z
#
#     # 模
#     def mod(self:'Plural')->complex:
#         r = self.real
#         i = self.imag
#         z = complex(r,i)
#         return abs(z)
#
#     #展示复数
#     def toString(self:'Plural')->None:
#         if self.imag >= 0:
#             print(f'复数为：{self.real}+{self.imag}j')
#         else:
#             print(f'复数为：{self.real}{self.imag}j')
#
#
# # 静态方法
# # 加
# def add(x:complex,y:complex)->complex:
#     r = x.real + y.real
#     i = x.imag + y.imag
#     z = complex(r,i)
#     return z
#
# # 减
# def sub(x:complex,y:complex)->complex:
#     r = x.real - y.real
#     i = x.imag - y.imag
#     z = complex(r,i)
#     return z
#
# # 乘
# def mul(x:complex,y:complex)->complex:
#     r = x.real * y.real - x.imag * y.imag
#     i = x.real * y.imag + x.imag * y.real
#     z = complex(r,i)
#     return z
#
# # 模
# def mod(x:complex)->complex:
#     return abs(x)
#
# #展示复数
# def toString(x:complex)->None:
#     if x.imag >= 0:
#         print(f'复数为：{x.real}+{x.imag}j')
#     else:
#         print(f'复数为：{x.real}{x.imag}j')
#
# def main():
#     # 对象方法
#     x = Plural(2,4)
#     y = Plural(1,-3)
#
#     print('-----------------对象方法：--------------------')
#     print(f"复数的加：{str(x.add(y)).strip('()')}")
#     print(f"复数的减：{str(x.sub(y)).strip('()')}")
#     print(f"复数的乘：{str(x.mul(y)).strip('()')}")
#     print(f"复数的模：{x.mod()}")
#     y.toString()
#
#
#     x = 2 + 4j
#     y = 1 + -3j
#     print('-----------------静态方法：--------------------')
#     print(f"复数的加：{str(add(x,y)).strip('()')}")
#     print(f"复数的减：{str(sub(x,y)).strip('()')}")
#     print(f"复数的乘：{str(mul(x,y)).strip('()')}")
#     print(f"复数的模：{mod(x)}")
#     toString(y)
#
# if '__main__' == __name__:
#     main()


"""
实验题目 3：字符串类操作实现
具体要求：
从键盘输入若干行文字，最后输入的一行为“end”，代表结束标记。
(1) 统计该段文字中英文字母的个数。
(2) 将其中的所有单词 the 全部改为 a，输出结果。
(3) 将该文字段所有的数字串找出来输出。
"""
# import re
# def stati_en_zh(words:str)->None:
#     print(f"中文个数：{len(re.findall(r"[\u4e00-\u9fff]",words))}")
#     print(f"英文个数：{len(re.findall(r"[a-zA-Z]",words))}")
#
# def changed_the_to_a(words:str)->None:
#     print('-------将其中的所有单词 the 全部改为 a--------')
#     words = words.replace('the','a')
#     print(f"新字段为：{words}")
#
# def show_num(words:str)->None:
#     num_list = re.findall(r'\d+',words)
#
#     print("-----------所有数字串输出-------------")
#     for num in num_list:
#         print(num,end=' ')
#
# def main():
#     flag = True
#     words = ''
#     while flag:
#         words = input("请输入若干文字，以后缀end结尾：")
#         if words[-3:] != 'end':
#             print('请以end结尾！重新输入！')
#         else:
#             flag = False
#
#     stati_en_zh(words)
#     changed_the_to_a(words)
#     show_num(words)
#
# if __name__ == '__main__':
#     main()

"""
实验题目 2：计算器实现
具体要求：
实现一个计算器程序，支持加、减、乘、除、求余、求平方根等运算。
"""
# def add(a,b):
#     return a+b
#
# def sub(a,b):
#     return a-b
#
# def mul(a,b):
#     return a*b
#
# def div(a,b):
#     if b == 0:
#         print(f"{b}不能为零！请重新输入！")
#     else:
#         return a/b
#
# def yu(a,b):
#     return a%b
#
# def sqt(a):
#     if a < 0:
#         print(f'{a}不能为负数！请重新输入！')
#     else:
#         return a ** 0.5
#
# def main():
#     while True:
#         print('===== 简易计算器 =====')
#         print('支持运算：+  -  *  /  %  sqrt')
#         print('选项有：+  -  *  /  %  sqrt')
#         print('输入 q 作为运算符可退出程序')
#         print('=======================')
#
#         key=input('请输入对应的符号：')
#
#         match key:
#             case 'q':
#                 print("程序退出！")
#                 break
#
#             case '+':
#                 a = int(input("输入第一个数："))
#                 b = int(input("输入第二个数："))
#                 print(f'{a}+{b}={add(a,b)}\n')
#
#             case '-':
#                 a = int(input("输入第一个数："))
#                 b = int(input("输入第二个数："))
#                 print(f'{a}-{b}={sub(a, b)}\n')
#
#             case '*':
#                 a = int(input("输入第一个数："))
#                 b = int(input("输入第二个数："))
#                 print(f'{a}*{b}={mul(a, b)}\n')
#
#             case '/':
#                 a = int(input("输入第一个数："))
#                 b = int(input("输入第二个数："))
#                 print(f'{a}/{b}={div(a, b)}\n')
#
#             case '%':
#                 a = int(input("输入第一个数："))
#                 b = int(input("输入第二个数："))
#                 print(f'{a}%{b}={yu(a, b)}\n')
#
#             case 'sqrt':
#                 a = int(input("输入一个数："))
#                 print(f'根号{a}={sqt(a)}\n')
#
#             case _:
#                 print('非法字符！重新输入！\n')
#
# if __name__ == '__main__':
#     main()


"""
实验题目 3：阶乘实现异常处理
具体要求：
设计一个求 n! 的方法，结果为一个长整数。编写一个程序从键盘输入一个数给整数 K 赋值，然后调用求 n! 的方法求 K!，在程序中规划处理如下异常情况：
（1）输入的数不是一个整数，而是实数，则不计算；
（2）输入的数据是一个十六进制表示形式的串，如 0x1a，则取串的后续部分 “1a” 转化为十进制数，再进行计算。 
提示：通过 Integer.parseInt (String , 16) 方法可将串按十六进制识别转化为十进制。
"""


# # n!实现
# def factorial(n):
#     num = 1
#     for i in range(1, n + 1):
#         num = num * i
#
#     return num
#
#
# # 判断是否为十六进制
# def is_16(s):
#     s2 = s.lower()
#
#     # 带0x前缀
#     if s2[:2] == '0x':
#         try:
#             int(s2, 16)
#             return True
#         except ValueError:
#             return False
#
#     #不带0x前缀，但含有a-f字母，按16进制理解
#     if any(c in 'abcdef' for c in s2):
#         try:
#             int(s2, 16)
#             return True
#         except ValueError:
#             return False
#
#     return False
#
# # 判断是否为十进制
# def is_10(s):
#     try:
#         int(s, 10)
#         return True
#     except ValueError:
#         return False
#
# def main():
#     while True:
#         s = input("请输入一个数求K的K！：")
#         if is_16(s) or is_10(s):
#             break
#         print("不是整数！请重新输入！\n")
#
#     if is_16(s):
#         K = int(s,16)
#
#     else :
#         K = int(s,10)
#
#     print(f'{K}的{K}!是{factorial(K)}')
#
#
#
#
# if __name__ == '__main__':
#     main()



"""
实验题目 1：多线程技术模拟龟兔赛跑
具体要求：
利用多线程技术模拟龟兔赛跑的场面，
设计一个线程类模拟参与赛跑的角色，
创建该类的两个对象分别代表乌龟和兔子，兔子跑速快，但在中间休息的睡眠时间长些，到终点线程运行结束。
"""


"""
实验题目 2：选号程序实现
具体要求：
编写选号程序，在窗体中安排 6 个标签，每个标签上显示 0~9 之间的一位数字，
每位数字用一个线程控制其变化，单击 “停止” 则所有标签数字停止变化。
"""


"""
实验题目 3：学生成绩管理系统实现
具体要求：
编写一个学生成绩管理程序，内容包括学号、姓名，以及数学、外语、Java等课程的成绩，
设计一个文件管理程序，实现如下功能：
（1）录入10个学生的数据，写入文件；
（2）从文件中读取数据，计算每位学生的所有课程平均分；
（3）计算全部学生的数学平均分。
"""
