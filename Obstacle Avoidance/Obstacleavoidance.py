from typing import ParamSpec
import statistics

# Class to represent fuzzy membership functions for different attributes
class Memberships:
    def __init__(self, name, parameters):
        # Initialize the membership with a name and associated parameters
        self.name = name
        self.parameters = parameters

# Dictionary storing membership functions for different attributes
membership_dict = {
    'FRS': Memberships(['near', 'medium', 'far'], [[0, 0.25, 0.6], [0.25, 0.6, 0.7], [0.6, 0.7, 1]]),
    'F': Memberships(['near', 'medium', 'far'], [[0, 0.25, 0.75], [0.25, 0.75, 0.85], [0.75, 0.85, 1]]),
    'FLS': Memberships(['near', 'medium', 'far'], [[0, 0.25, 0.6], [0.25, 0.6, 0.7], [0.6, 0.7, 1]]),
    'Speed': Memberships(['low', 'medium', 'high'], [[0.01, 0.05, 0.1], [0.1, 0.15, 0.2], [0.2, 0.25, 0.3]]),
    'Direction': Memberships(['left', 'straight', 'right'], [[-0.3, -0.2, -0.1], [-0.1, 0, 0.1], [0.1, 0.2, 0.3]])
}

# Dictionary storing rules set for different actions
rules_dict = {  
    # RBS     R      RFS       Speed  Direction
    ('near', 'near', 'near'): ('low', 'left'),
    ('near', 'near', 'medium'): ('low', 'left'),
    ('near', 'near', 'far'): ('low', 'left'),
    ('near', 'medium', 'near'): ('low', 'left'),
    ('near', 'medium', 'medium'): ('low', 'left'),
    ('near', 'medium', 'far'): ('low', 'left'),
    ('near', 'far', 'near'): ('low', 'left'),
    ('near', 'far', 'medium'): ('low', 'left'),
    ('near', 'far', 'far'): ('low', 'left'),
    
    ('medium', 'near', 'near'): ('low', 'left'),
    ('medium', 'near', 'medium'): ('low', 'left'),
    ('medium', 'near', 'far'): ('low', 'left'),
    ('medium', 'medium', 'near'): ('low', 'left'), 
    ('medium', 'medium', 'medium'): ('low', 'left'), 
    ('medium', 'medium', 'far'): ('low', 'left'), 
    ('medium', 'far', 'near'): ('low', 'left'), 
    ('medium', 'far', 'medium'): ('low', 'left'),
    ('medium', 'far', 'far'): ('low', 'left'),

    ('far', 'near', 'near'): ('low', 'left'), 
    ('far', 'near', 'medium'): ('low', 'left'),
    ('far', 'near', 'far'): ('low', 'left'), 
    ('far', 'medium', 'near'): ('low', 'left'),
    ('far', 'medium', 'medium'): ('low', 'left'),
    ('far', 'medium', 'far'): ('low', 'left'),   
    ('far', 'far', 'near'): ('low', 'left'),
    ('far', 'far', 'medium'): ('low', 'left'),
    ('far', 'far', 'far'): ('low', 'straight')   
}


def find_median(member, attr):
    # Retrieve the list of membership values corresponding to the attribute 'attr' and member 'member'
    membership_values = membership_dict[attr].parameters[membership_dict[attr].name.index(member)]
    
    # Return the median of the membership values using the 'statistics.median' function
    return statistics.median(membership_values)


def firing_strength(membership_list):
    # Initialize an empty list to store the firing strengths of all fuzzy rules
    firing_set = []

    # Indices for the fuzzy rule combinations (specifies combinations of RFS, RBS, Speed, and Direction)
    indices = [
        (0, 2, 4), (0, 2, 5),
        (0, 3, 4), (0, 3, 5),
        (1, 2, 4), (1, 2, 5),
        (1, 3, 4), (1, 3, 5),
    ]

    # Iterate over each fuzzy rule combination
    for idx in indices:
        # Calculate the minimum membership degree from the three attributes involved in the rule (RFS, RBS, Speed/Direction)
        min_value = min(membership_list[idx[0]][0], membership_list[idx[1]][0], membership_list[idx[2]][0])

        # Retrieve the rule associated with the current combination of fuzzy sets (RFS, RBS, Speed/Direction)
        rule = rules_dict.get((membership_list[idx[0]][2], membership_list[idx[1]][2], membership_list[idx[2]][2]))

        # Append the firing strength to the firing_set
        # Each entry in the firing set contains the firing strength (min_value), the median of Speed, and the median of Direction
        firing_set.append([min_value, find_median(rule[0], 'Speed'), find_median(rule[1], 'Direction')])

    # Return the calculated firing set, which will be used for defuzzification
    return firing_set


def speed_calc(firing_set):
    # Initialize variables for total and fuzzy set centroid (fs_centroid)
    total = 0
    fs_centroid = 0

    # Loop through each item in the firing set
    for fs in firing_set:
        # Calculate the weighted sum of the firing strength and the speed
        fs_centroid += (fs[0] * fs[1])
        # Accumulate the total firing strength
        total += fs[0]

    # Return the weighted average (centroid) of speed, or 0 if total firing strength is 0
    return fs_centroid / total if total != 0 else 0


def direction_calc(firing_set):
    # Initialize variables for total firing strength and fuzzy set centroid (fs_centroid)
    total = 0
    fs_centroid = 0

    # Loop through each item in the firing set
    for fs in firing_set:
        # Calculate the weighted sum of the firing strength and the direction
        fs_centroid += (fs[0] * fs[2])
        # Accumulate the total firing strength
        total += fs[0]

    # Return the weighted average (centroid) of direction, or 0 if total firing strength is 0
    return fs_centroid / total if total != 0 else 0

def defuzzification(firing_set):
    # Calculate the defuzzified speed using the weighted average from the firing set
    speed = speed_calc(firing_set)
    
    # Calculate the defuzzified direction using the weighted average from the firing set
    direction = direction_calc(firing_set)

    # Return the defuzzified values for both speed and direction as a list
    return [speed, direction]

def find_intervals_containing_value(parameters, x):
    # Initialize an empty list to store intervals containing the value x
    interval_list = []

    # If x is greater than 1, set it to 1 (clamping to the upper bound)
    if x > 1:
        x = 1

    # Iterate over the list of parameters (membership function intervals)
    for i in range(len(parameters)):
        param = parameters[i]  # Get the current parameter (membership function values)
        left = param[0]  # Initialize the left endpoint of the interval

        # Check if x is within the current interval (param[0] to param[-1])
        if param[-1] >= x and param[0] <= x:
            # Iterate over the values in the current parameter (membership function)
            for right in param:
                # If the current value (right) is greater than or equal to x,
                # we know x belongs in this interval, so we append it to the list
                if right >= x:
                    # Append the index of the interval, the left bound, and the right bound to the list
                    interval_list.append([i, left, right])
                    break
                else:
                    # If right is smaller than x, move the left bound to the current right value
                    left = right

    # Return the list of intervals that contain x
    return interval_list


def raising_edge(x, max, min):
    # Calculate the membership value for the "raising edge" (increasing membership)
    # This function normalizes 'x' to the range [min, max]
    return (x - min) / (max - min) if max - min != 0 else 0

def falling_edge(x, max, min):
    # Calculate the membership value for the "falling edge" (decreasing membership)
    # This function normalizes 'x' to the range [min, max] in reverse (falling)
    return (max - x) / (max - min) if max - min != 0 else 0

def get_degree(membership_list, attr, parameters, name, x):
    # Find the intervals in the fuzzy sets that contain the value x
    matching_intervals = find_intervals_containing_value(parameters, x)

    # Case 1: If there's exactly one interval containing x, fully assign membership (1)
    if len(matching_intervals) == 1:
        # Append the degree of membership for the single matching interval (full membership = 1)
        membership_list.append([1, attr, name[matching_intervals[0][0]]])
        membership_list.append([1, attr, name[matching_intervals[0][0]]])

    # Case 2: If there are multiple intervals containing x (fuzzy overlap), calculate the membership degrees
    elif len(matching_intervals) > 1:
        # Extract the left and right bounds of the two overlapping intervals
        a, b = matching_intervals[0][1], matching_intervals[0][2]  # First interval bounds
        c, d = matching_intervals[1][1], matching_intervals[1][2]  # Second interval bounds

        # Calculate the degree of membership for the falling edge (left side) of the first interval
        MFD = falling_edge(x, d, c)
        # Calculate the degree of membership for the raising edge (right side) of the second interval
        MFR = raising_edge(x, b, a)

        # Append the calculated degrees of membership to the list
        membership_list.append([MFD, attr, name[matching_intervals[0][0]]])
        membership_list.append([MFR, attr, name[matching_intervals[1][0]]])

    # Return the updated membership list
    return membership_list


def calculate_all_memberships(rfront, front, lfront):
    # Initialize an empty list to store the membership degrees
    membership_list = []

    # Calculate the degree of membership for the right front sensor (rfront)
    # 'FRS' is the fuzzy set for the right front sensor
    membership_list = get_degree(membership_list, 'FRS', membership_dict['FRS'].parameters, membership_dict['FRS'].name, rfront)
    
    # Calculate the degree of membership for the front sensor (front)
    # 'F' is the fuzzy set for the front sensor
    membership_list = get_degree(membership_list, 'F', membership_dict['F'].parameters, membership_dict['F'].name, front)
    
    # Calculate the degree of membership for the left front sensor (lfront)
    # 'FLS' is the fuzzy set for the left front sensor
    membership_list = get_degree(membership_list, 'FLS', membership_dict['FLS'].parameters, membership_dict['FLS'].name, lfront)

    # Calculate the firing strength based on the membership list
    firing_set = firing_strength(membership_list)
    
    # Perform defuzzification to calculate the final control values (e.g., speed and direction)
    value = defuzzification(firing_set)

    # Return the final value, which could be a list of defuzzified outputs
    return value



