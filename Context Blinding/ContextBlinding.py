import RightEdgeFollowing
import Obstacleavoidance

# Class to represent fuzzy membership functions for different attributes
class Memberships:
    def __init__(self, name, parameters):
        # Initialize the membership with a name and associated parameters
        self.name = name
        self.parameters = parameters

# Dictionary storing membership functions for different attributes
membership_dict = {
    'Front': Memberships(['near'], [[0, 0.45, 0.65]]),
    'Right': Memberships(['near'], [[0.65, 0.8, 1]])
}

def fuzzification(distance, member):
    # Ensure that the distance is not greater than 1 (clamp to 1)
    distance = min(distance, 1)

    # Retrieve the fuzzy set parameters for the given member (e.g., 'Front', 'Right')
    parameter = membership_dict[member].parameters[0]

    # Handle fuzzification for the 'Front' member
    if member == 'Front':
        # If the distance is less than the third parameter of the fuzzy set, return full membership (1)
        if parameter[2] > distance:
            return 1
        else:
            return 0  # If distance is greater than the third parameter, return no membership (0)

    # Handle fuzzification for the 'Right' member
    if member == 'Right':
        # If the distance is between the first and third parameters of the fuzzy set, return full membership (1)
        if parameter[2] >= distance and parameter[0] <= distance:
            return 1
        else:
            return 0  # If distance is outside the range, return no membership (0)


def defuzzification(oa_val, re_val, membership_right_near, membership_front_near):
    # Calculate the weighted sum of the output values, weighted by their respective membership degrees
    calc = (oa_val * membership_front_near) + (re_val * membership_right_near)
    
    # Normalize by the sum of the membership degrees to get the weighted average
    value = calc / (membership_right_near + membership_front_near)
    
    # Return the final defuzzified value (a crisp number)
    return value


def calculate_speed_direction(rfront, lfront, fright, bright):
    # Step 1: Determine the minimum distance between left and right front sensors for 'Front' distance
    front_distance = min(rfront, lfront)
    
    # Step 2: Determine the minimum distance between right front and right back sensors for 'Right' distance
    right_distance = min(fright, bright)

    # Step 3: Fuzzify the distance values to calculate membership degrees for 'Front' and 'Right'
    membership_front_near = fuzzification(front_distance, 'Front')  # Fuzzification for front distance
    membership_right_near = fuzzification(right_distance, 'Right')  # Fuzzification for right distance

    # Step 4: Use the sensor data to calculate obstacle avoidance (OA) and right edge following (RE) memberships
    front = min(rfront, lfront)  # Minimum of the front sensor distances (left and right)
    
    # Calculate all memberships for obstacle avoidance and right edge following using the respective fuzzy systems
    OA = Obstacleavoidance.calculate_all_memberships(rfront, front, lfront)
    RE = RightEdgeFollowing.calculate_all_memberships(fright, bright)
    
    # Step 5: Adjust membership degrees in special cases (e.g., both memberships being 0 or both being 1)
    # If both 'Front' and 'Right' memberships are 0, set the membership of 'Right' to 1 (allowing movement)
    if membership_right_near == 0 and membership_front_near == 0:
        membership_right_near = 1
    
    # If both memberships are 1 (i.e., fully close to obstacles in both directions), set 'Right' membership to 0
    # to avoid conflicts and ensure the robot doesn't try to move in both directions.
    if membership_right_near == 1 and membership_front_near == 1:
        membership_right_near = 0

    # Step 6: Calculate the speed and direction by defuzzifying the results of obstacle avoidance and edge following
    speed = defuzzification(OA[0], RE[0], membership_right_near, membership_front_near)  # Calculate speed
    direction = defuzzification(OA[1], RE[1], membership_right_near, membership_front_near)  # Calculate direction

    # Step 7: Return the calculated speed and direction as a list
    return [speed, direction]




