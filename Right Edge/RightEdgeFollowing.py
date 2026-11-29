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
    'RFS': Memberships(['near', 'medium', 'far'], [[0, 0.6, 0.65], [0.6, 0.65, 0.7], [0.65, 0.7, 1]]),
    'RBS': Memberships(['near', 'medium', 'far'], [[0, 0.6, 0.65], [0.6, 0.65, 0.7], [0.65, 0.7, 1]]),
    'Speed': Memberships(['low', 'medium', 'high'], [[0.01, 0.05, 0.1], [0.1, 0.15, 0.2], [0.2, 0.25, 0.3]]),
    'Direction': Memberships(['left', 'straight', 'right'], [[-0.3, -0.2, -0.1], [-0.1, 0, 0.1], [0.1, 0.2, 0.3]])
}

# Dictionary storing rules set for different actions
rules_dict = {
    #RFS      #RBS     #Speed  #Direction
    ('near', 'near'): ('low', 'left'),
    ('near', 'medium'): ('low', 'left'),
    ('near', 'far'): ('low', 'left'),
    ('medium', 'near'): ('low', 'right'),
    ('medium', 'medium'): ('medium', 'straight'),
    ('medium', 'far'): ('medium', 'left'),
    ('far', 'near'): ('low', 'right'), 
    ('far', 'medium'): ('medium', 'right'),
    ('far', 'far'): ('low', 'right')
}

def find_median(member, attr):
    # Retrieve the list of membership values corresponding to the attribute 'attr' and member 'member'
    membership_values = membership_dict[attr].parameters[membership_dict[attr].name.index(member)]
    
    # Return the median of the membership values using the 'statistics.median' function
    return statistics.median(membership_values)


def firing_strength(membership_list):
    # Initialize an empty list to store the firing set
    firing_set = []

    # Define the indices for the fuzzy rule combinations
    indices = [
        (0, 2), (0, 3), (1, 2), (1, 3)
    ]

    # Loop through each index pair in the indices list
    for idx in indices:
        # Calculate the minimum value of the fuzzy membership degrees for the two inputs
        min_value = min(membership_list[idx[0]][0], membership_list[idx[1]][0])
        
        # Retrieve the corresponding rule from the rules dictionary
        rule = rules_dict.get((membership_list[idx[0]][2], membership_list[idx[1]][2]))

        # Append the firing strength, the median speed, and the median direction to the firing set
        firing_set.append([min_value, find_median(rule[0], 'Speed'), find_median(rule[1], 'Direction')])

    # Return the final firing set containing the rule results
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
    # Initialize an empty list to store the intervals that contain the value x
    interval_list = []
    
    # Ensure x is bounded between 0 and 1
    x = min(x, 1)
    
    # Loop through each set of parameters (each parameter corresponds to an interval)
    for i in range(len(parameters)):
        param = parameters[i]
        left = param[0]  # Start of the current interval
        
        # Check if x is within the range of the current interval
        if param[-1] >= x and param[0] <= x:
            # Loop through the current interval values (parameters)
            for right in param:
                # If the current value is greater than or equal to x, it marks the right side of the interval
                if right >= x:
                    # Add the interval (index, left, right) to the list
                    interval_list.append([i, left, right])
                    break
                else:
                    # Otherwise, update left to the current value and continue checking
                    left = right

    # Return the list of intervals containing x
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
    # Find intervals in the given 'parameters' where the value x falls
    matching_intervals = find_intervals_containing_value(parameters, x)

    # Case 1: If x falls in exactly one interval, assign full membership (1)
    if len(matching_intervals) == 1:
        # The first and second entries refer to the same interval
        membership_list.append([1, attr, name[matching_intervals[0][0]]])
        membership_list.append([1, attr, name[matching_intervals[0][0]]])
    
    # Case 2: If x falls in more than one interval, calculate fuzzy degrees using edges
    elif len(matching_intervals) > 1:
        # Get the left and right boundaries of the first matching interval
        a, b = matching_intervals[0][1], matching_intervals[0][2]
        
        # Get the left and right boundaries of the second matching interval
        c, d = matching_intervals[1][1], matching_intervals[1][2]

        # Calculate the degree of membership for the falling edge (for the first interval)
        MFD = falling_edge(x, d, c)
        
        # Calculate the degree of membership for the raising edge (for the second interval)
        MFR = raising_edge(x, b, a)

        # Append the degrees of membership for both intervals
        membership_list.append([MFD, attr, name[matching_intervals[0][0]]])
        membership_list.append([MFR, attr, name[matching_intervals[1][0]]])

    # Return the updated membership list
    return membership_list


def calculate_all_memberships(fright, bright):
    # Initialize an empty list to hold the membership values
    membership_list = []

    # Calculate the membership degrees for the 'RFS' (Right Front Sensor) fuzzy set based on the value of 'fright'
    membership_list = get_degree(membership_list, 'RFS', membership_dict['RFS'].parameters, membership_dict['RFS'].name, fright)

    # Calculate the membership degrees for the 'RBS' (Right Back Sensor) fuzzy set based on the value of 'bright'
    membership_list = get_degree(membership_list, 'RBS', membership_dict['RBS'].parameters, membership_dict['RBS'].name, bright)

    # Calculate the firing strengths of all the fuzzy rules based on the current membership list
    firing_set = firing_strength(membership_list)

    # Perform defuzzification on the firing set to obtain the crisp output values for speed and direction
    value = defuzzification(firing_set)

    # Return the defuzzified values (speed and direction) as the result
    return value

