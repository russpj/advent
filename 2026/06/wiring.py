#!/usr/bin/env python3

# wiring
'''Advent of code (2026) day 06 wiring'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time
from collections import deque


app_name = 'wiring.py'


def add_wire(network: dict, source: int, destination: int) -> None:
    if source in network:
        network[source].append(destination)
    else:
        network[source] = [destination]


def parse_network(input_file, verbose=False):
    network = {}
    for line in input_file:
        terminals = line.split('-')
        source = terminals[0]
        destinations = terminals[1].split(',')
        for destination in destinations:
            add_wire(network, int(source), int(destination))
            add_wire(network, int(destination), int(source))
    return network


def find_corners(network, verbose=False) -> list:
    corners = []
    for node in network:
        if len(network[node]) == 2:
            corners.append(node)
    return corners


def find_last_artwork(network, guards: list) -> int:
    queue = deque()
    found_nodes = set()
    last_art_work = 0
    for guard in guards:
        queue.append(guard)

    while queue:
        node = queue.popleft()
        if node not in found_nodes:
            found_nodes.add(node)
            last_art_work = node
            for destination in network[node]:
                queue.append(destination)
    return last_art_work


def distance(network, start: int, end: int) -> int:
    queue = deque()
    found_nodes = set()
    queue.append((start, 0))

    while queue:
        trace = queue.popleft()
        node = trace[0]
        distance = trace[1]
        if node == end:
            return distance
        else:
            for next_node in network[node]:
                if next_node not in found_nodes:
                    queue.append((next_node, distance+1))
                    found_nodes.add(next_node)
    return 0


def coords_at_distance(start_coords: tuple[int, int], distance: int) -> set:
    coords = set()
    for first_delta in range(distance+1):
        second_delta = distance-first_delta
        coord = (start_coords[0]+first_delta, start_coords[1]+second_delta)
        coords.add(coord)
        coord = (start_coords[0]-first_delta, start_coords[1]+second_delta)
        coords.add(coord)
        coord = (start_coords[0]+first_delta, start_coords[1]-second_delta)
        coords.add(coord)
        coord = (start_coords[0]-first_delta, start_coords[1]-second_delta)
        coords.add(coord)
    return coords
    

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
            network = parse_network(input_file, verbose)
            if verbose:
                print(f'The network has {len(network)} terminals.')
    else:
        print(f'Invalid Arguments: {command_line_documentation}')
        exit(2)

    time_start = process_time()
    corners = find_corners(network)
    for part in parts:
        print(f'Processing part {part}')
        if part == '1':
            if verbose:
                print(f'The corners are: {corners}')
            center = find_last_artwork(network, corners)
            print(f'The center of the network is {center}')

        if part == '2':
            start_nodes = [1, 2, 3]
            if input_file_name == 'example.txt':
                given_coords = [(11,20), (10,22), (12,20)]
                end_node = 7
            else:
                given_coords = [(47,30), (29,59), (56,35)]
                end_node = 2026
            coordinate_sets = []
            for index in range(len(start_nodes)):
                node = start_nodes[index]
                target_distance = distance(network, node, end_node)
                if verbose:
                    print(f'Distance ({node},{end_node}): '
                          f'{target_distance} '
                          f'from {given_coords[index]}')
                coords = coords_at_distance(given_coords[index], 
                                            target_distance)
                coordinate_sets.append(coords)
            if verbose:
                for index in range(len(start_nodes)):
                    print(f'{start_nodes[index]} companions: '
                          f'{coordinate_sets[index]}')
            candidate_set = coordinate_sets[0] & coordinate_sets[1] & coordinate_sets[2]
            print(f'The candidates for {end_node} are {candidate_set}')

    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])