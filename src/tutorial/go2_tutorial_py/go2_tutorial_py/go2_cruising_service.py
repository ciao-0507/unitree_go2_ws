'''
    需求：处理客户端提交的数据（0或非0)
          如果是0:停止巡航
          如果非0:开始巡航
          不管提交什么数据，都需要响应机器人的位置信息。
    流程：
        1.创建服务端；
        2.回调函数处理请求，分情况处理（控制机器人巡航），最后响应结果。
'''

# 1.导包;
import rclpy
from rclpy.node import Node
from go2_tutorial_inter.srv import Cruising
from geometry_msgs.msg import Point
from nav_msgs.msg import Odometry
from unitree_api.msg import Request 
from .sport_model import ROBOT_SPORT_API_IDS
import json

'''
发送如下指令可控制机器狗巡航启停
ros2 service call /cruising go2_tutorial_inter/srv/Cruising "{flag: 1}"
ros2 service call /cruising go2_tutorial_inter/srv/Cruising "{flag: 0}"
'''

# 3.自定义节点类；
class Go2CruisingService(Node):
    def __init__(self):
        super().__init__("go2_cruising_service")
        
        # 创建服务端
        self.service = self.create_service(Cruising, "cruising", self.cru_cb)
        self.point = Point()
        self.odom_sub = self.create_subscription(Odometry, "odom", self.odom_cb, 10)
        
        # 声明巡航目标参数
        self.declare_parameter("x", 0.3)
        self.declare_parameter("y", 0.0)
        self.declare_parameter("z", 0.0)
        
        # 创建发布对象
        self.req_pub = self.create_publisher(Request, "/api/sport/request", 10)
        
        # 关键修改：引入状态变量和控制定时器
        self.is_cruising = False  # 巡航状态标志
        self.cruising_timer = None  # 用于控制巡航的定时器
        
        # 获取API ID
        self.api_move_id = ROBOT_SPORT_API_IDS["MOVE"]
        self.api_stop_id = ROBOT_SPORT_API_IDS["STOPMOVE"]
        self.api_stand_id = ROBOT_SPORT_API_IDS["BALANCESTAND"] # 可选，用于初始站姿

    def send_sport_request(self, api_id, x=0.0, y=0.0, z=0.0):
        """发送运动指令的辅助函数"""
        req = Request()
        req.header.identity.api_id = api_id
        js = {"x": x, "y": y, "z": z}
        req.parameter = json.dumps(js)
        self.req_pub.publish(req)
        self.get_logger().info(f"发布指令: api_id={api_id}, x={x}, y={y}, z={z}")

    def cruising_timer_callback(self):
        """巡航定时器的回调函数：持续发送移动指令"""
        if self.is_cruising:
            x = self.get_parameter("x").value
            y = self.get_parameter("y").value
            z = self.get_parameter("z").value
            self.send_sport_request(self.api_move_id, x, y, z)

    def cru_cb(self, request: Cruising.Request, response: Cruising.Response):
        """处理客户端请求的回调函数"""
        flag = request.flag
        
        if flag != 0:  # 开始巡航
            if not self.is_cruising:
                self.get_logger().info("开始巡航")
                self.is_cruising = True
                # 创建并启动巡航定时器（100ms间隔）
                if self.cruising_timer is None:
                    self.cruising_timer = self.create_timer(0.1, self.cruising_timer_callback)
            else:
                self.get_logger().info("已在巡航状态")
                
        else:  # 停止巡航
            if self.is_cruising:
                self.get_logger().info("结束巡航")
                self.is_cruising = False
                # 停止巡航定时器
                if self.cruising_timer is not None:
                    self.destroy_timer(self.cruising_timer)
                    self.cruising_timer = None
                # 发送一次停止指令
                self.send_sport_request(self.api_stop_id)
            else:
                self.get_logger().info("已在停止状态")
        
        # 设置响应数据
        response.point = self.point
        return response

    def odom_cb(self, odom: Odometry):
        """里程计回调函数"""
        self.point = odom.pose.pose.position


def main():
    # 2.初始化ROS2客户端;
    rclpy.init()
    # 4.调用spin函数,并传入节点对象指针；
    rclpy.spin(Go2CruisingService())
    # 5.释放资源；
    rclpy.shutdown()

if __name__ == '__main__':
    main()