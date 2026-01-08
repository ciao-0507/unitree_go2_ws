"""
需求：
步骤:
    1.导包
    2.初始化 ROS2 客户端
    3.定义节点类
    
    4.调用spin函数,并传入节点对象
    5.释放资源
"""

# 1.导包
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import math

# 3.定义节点类
class Go2State(Node):
    def __init__(self):
        super().__init__("go2_state")
        #第一次获取里程计消息的标记
        self.is_first = True
        #记录点坐标对应的变量
        self.last_x = 0.0
        self.last_y = 0.0
        #阈值设置为参数
        self.declare_parameter("distance",0.5)

        self.odom_sub = self.create_subscription(Odometry,"odom",self.odom_cb,10)

    def odom_cb(self,odom : Odometry):
        #获取当前位置
        x = odom.pose.pose.position.x
        y = odom.pose.pose.position.y

        #设置第一个记录点
        if self.is_first:
            self.last_x = x
            self.last_y = y
            self.is_first = False
            self.get_logger().info("原点坐标:(%.2f,%.2f)" % (x,y))
            return
        
        #计算是否超出距离
        dis_x = x - self.last_x
        dis_y = y - self.last_y

        distance = math.sqrt(dis_x**2 + dis_y**2)
        
        # 判断
        if distance >= self.get_parameter("distance").get_parameter_value().double_value:
            self.get_logger().info("坐标:(%.2f,%.2f)" % (x,y))
            #更新上次位置
            self.last_x = x
            self.last_y = y

def main():
    # 2.初始化 ROS2 客户端
    rclpy.init()
    # 4.调用spin函数,并传入节点对象
    rclpy.spin(Go2State())
    # 5.释放资源
    rclpy.shutdown()

if __name__ == '__main__':
    main()