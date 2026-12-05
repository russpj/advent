#!/usr/bin/env python3

# waypoints
'''Advent of code (2026) day 02 waypoints'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time


app_name = 'waypoints.py'


def distance_to_next(start: int, dest: int, limit: int) -> int:
    distance = (dest+limit - start)%limit
    if not distance:
        distance = limit
    return distance


def build_distance_table(waypoints: list) -> dict:
    distance_table = {}
    limit = len(waypoints)
    for start in range(limit):
        for dest in range(limit):
            distance = distance_to_next(start, dest, limit)
            distance_table[(waypoints[start], waypoints[dest])] = distance
    return distance_table


def run_program(program, distance_table) -> int:
    total_distance = 0
    start = 'r'
    for flag in program:
        dest = flag
        leg_distance = distance_table[(start, dest)]
        total_distance += leg_distance
        start = dest
    return total_distance


def main(arguments):
    program_name = app_name
    command_line_documentation = (f'{program_name} --help'
                                    ' --verbose --part [1|2]'
                                    ' --file [input file]')
    verbose = False
    input_file_name = ''
    parts = []

    try:
        opts, args = getopt(arguments, "hvp:f:", 
                            ("help", "verbose", "part=", "file="))
    except GetoptError:
        print(f'Invalid Arguments: {command_line_documentation}')
        exit(2)

    for opt, arg in opts:	
        if opt in ('-h', '--help'):
            print(f'usage: {command_line_documentation}')
            exit(0)

        if opt in ('-v', '--verbose'):
            verbose = True

        if opt in ('-f', '--file'):
            input_file_name = arg

        if opt in ('-p', '--part'):
            for part in arg:
                parts.append(part)

    if input_file_name:
        with open(input_file_name, 'r') as input_file:
            if verbose:
                print(f'Opened {input_file_name} for {app_name}')
            programs = input_file.readlines()

    time_start = process_time()
    waypoints = [color for color in "roygbv"]
    distance_table = build_distance_table(waypoints)
    if verbose:
        print(f'The waypoints are{waypoints}')

    for part in parts:
        print(f'Processing part {part}')
        if part == '1':
            for program in programs:
                program = program.strip()
                if verbose:
                    print(f'Program: {program}')
                total_distance = run_program(program, distance_table)
                print(f'The total distance traveled is {total_distance}')

        if part == '2':
            visit_order = waypoints[0:1] + waypoints[-1:0:-1]
            if verbose:
                print(f'The optimal visiting order is {visit_order}')
            sort_map = {}
            for index in range(len(visit_order)):
                sort_map[visit_order[index]] = index
            for program_string in programs:
                program = sorted(program_string.strip(), 
                                 key=lambda color : sort_map[color])
                total_distance = run_program(program, distance_table)
                print(f'the maximum distance traveled is {total_distance}')    
                
    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])