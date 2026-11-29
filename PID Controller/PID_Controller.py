import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from tf2_ros import TransformRegistration
from rclpy.qos import QoSProfile, ReliabilityPolicy


mynode_ = None
pub_ = None
regions_ = {
    'right': 0,
    'fright': 0,
    'bright': 0,
    'lfront': 0,
    'rfront': 0,
    'fleft': 0,
    'left': 0,
}
twstmsg_ = None

# main function attached to timer callback
def timer_callback():
    global pub_, twstmsg_
    if ( twstmsg_ != None ):
        pub_.publish(twstmsg_)


def clbk_laser(msg):
    global regions_, twstmsg_

    regions_ = {
        #LIDAR readings are anti-clockwise
        'lfront':  find_nearest (msg.ranges[0:15]),
        'rfront':  find_nearest (msg.ranges[345:360]), 
        'right':  find_nearest(msg.ranges[265:275]),
        'fright': find_nearest (msg.ranges[290:325]), 
        'bright':  find_nearest (msg.ranges[190:230]),
        'fleft':  find_nearest (msg.ranges[40:50]),
        'left':   find_nearest (msg.ranges[85:95])
        
    } 
    twstmsg_= movement()


# Find nearest point
def find_nearest(list):
    f_list = filter(lambda item: item > 0.0, list)  # exclude zeros
    return min(min(f_list, default=10), 10)

global ei , ep, ed, desired_distance
desired_distance = 0.4

# Declaring kp, ki, kd
kp = 0.001
ki = 0.0008
kd = 0.001

ei = 0.0
previous_error = 0.0

def PID_Controller(current_val, kp, ki, kd):
    # Declare the global variables for accumulated error (ei) and previous error (previous_error)
    global ei, previous_error

    # Calculate the current error (difference between desired distance and actual value)
    error = desired_distance - current_val  
    
    # Calculate the derivative term (change in error since the last measurement)
    ed = error - previous_error  
    
    # Update the previous error for the next iteration
    previous_error = error  
    
    # Update the accumulated error (integral term) if the total error doesn't exceed a threshold (100 in this case)
    if abs(error + ei) <= 100:
        ei = error + ei  # Accumulate the error over time
    
    # Calculate the PID control output (sum of proportional, integral, and derivative terms)
    pid_result = kp * error + ki * ei + kd * ed  
    
    # Return the PID result which can be used to adjust system behavior
    return pid_result


#Basic movement method
def movement():
    global regions_, mynode_

    #create an object of twist class, used to express the linear and angular velocity of the turtlebot
    msg = Twist()

    # Apply the PID controller to the 'right' and 'fright' distances
    right_distance_pid = PID_Controller(regions_['right'], kp, ki, kd)  # Get PID output for the 'right' distance
    fright_distance_pid = PID_Controller(regions_['fright'], kp, ki, kd)  # Get PID output for the 'fright' distance

    # Check if the 'fright' distance is less than the desired distance
    if regions_['fright'] < desired_distance:
        # If the 'fright' distance is too small, adjust robot's angular velocity to turn away from the obstacle
        msg.linear.x = 0.1  # Set forward speed (linear velocity)
        msg.angular.z = -fright_distance_pid  # Set angular velocity (turning direction based on PID result)
    else:
        # If the 'fright' distance is large enough, use the PID controller output for the 'right' distance to adjust the turning
        msg.linear.x = 0.1  # Set forward speed (linear velocity)
        msg.angular.z = right_distance_pid  # Set angular velocity (turning direction based on PID result)

    return msg

#used to stop the rosbot
def stop():
    global pub_
    msg = Twist()
    msg.angular.z = 0.0
    msg.linear.x = 0.0
    pub_.publish(msg)


def main():
    global pub_, mynode_, desired_distance
    rclpy.init()

    mynode_ = rclpy.create_node('reading_laser')

    # define qos profile (the subscriber default 'reliability' is not compatible with robot publisher 'best effort')
    qos = QoSProfile(
        depth=10,
        reliability=ReliabilityPolicy.BEST_EFFORT,
    )

    # publisher for twist velocity messages (default qos depth 10)
    pub_ = mynode_.create_publisher(Twist, '/cmd_vel', 10)

    # subscribe to laser topic (with our qos)
    sub = mynode_.create_subscription(LaserScan, '/scan', clbk_laser, qos)

    # Configure timer
    timer_period = 0.2  # seconds
    timer = mynode_.create_timer(timer_period, timer_callback)

    # Run and handle keyboard interrupt (ctrl-c)
    try:
        rclpy.spin(mynode_)
    except KeyboardInterrupt:
        stop()  # stop the robot
    except:
        stop()  # stop the robot
    finally:
        # Clean up
        mynode_.destroy_timer(timer)
        mynode_.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
