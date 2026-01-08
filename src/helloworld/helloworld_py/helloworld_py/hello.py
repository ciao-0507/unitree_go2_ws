"""
需求：编写第一个小程序，控制机器狗打招呼
步骤:
    1.创建发布对象；
    2.创建定时器；
    3.定时器中，调用发布对象发布速度指令；
"""

# 1.导包
import rclpy
from rclpy.node import Node
from unitree_api.msg import Request

# 3.定义节点类
class HelloWorldPy(Node):
    def __init__(self):
        super().__init__("HelloWorldPy_node_py")
        self.pub = self.create_publisher(Request,"/api/sport/request",10)
        self.timer = self.create_timer(1.0,self.on_timer)

    def on_timer(self):
        request = Request()
        request.header.identity = 1016
        self.pub.publish(request)

def main():
    # 2.初始化 ROS2 客户端
    rclpy.init()
    # 4.调用spin函数,并传入节点对象
    rclpy.spin(HelloWorldPy())
    # 5.释放资源
    rclpy.shutdown()

if __name__ == '__main__':
    main()