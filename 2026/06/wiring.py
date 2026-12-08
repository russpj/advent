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


def find_path(network: dict, start: int, end: int) -> list:
    queue = deque()
    found_nodes = {start: None}
    queue.append(start)

    while queue:
        node = queue.popleft()
        
        if node == end:
            break
        for next_step in network[node]:
            if next_step not in found_nodes:
                queue.append(next_step)
                found_nodes[next_step] = node
    path = []
    node = end
    while node:
        path.append(node)
        node = found_nodes[node]
    path.reverse()
    return path
    

def build_grid(network: dict, first_edge: list) -> list:
    grid = [first_edge]
    row = first_edge
    placed_nodes = set(first_edge)

    while len(row):
        next_row = []
        for node in row:
            for neighbor in network[node]:
                if neighbor not in placed_nodes:
                    next_row.append(neighbor)
                    placed_nodes.add(neighbor)
        if len(next_row):
            grid.append(next_row)
        row = next_row
    return grid


def find_coordinates(grid: list, targets: list) -> dict:
    coordinates = {}
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            if grid[row][col] in targets:
                coordinates[grid[row][col]] = (row, col)
    return coordinates


def transform_coordinates(coords: list) -> list:
    possible_coords = []
    possible_coords.append([(row, col) for (row, col) in coords])
    possible_coords.append([(-row, col) for (row, col) in coords])
    possible_coords.append([(-row, -col) for (row, col) in coords])
    possible_coords.append([(row, -col) for (row, col) in coords])
    possible_coords.append([(col, row) for (row, col) in coords])
    possible_coords.append([(-col, row) for (row, col) in coords])
    possible_coords.append([(-col, -row) for (row, col) in coords])
    possible_coords.append([(col, -row) for (row, col) in coords])
    return possible_coords


def find_translation(start_pos, end_pos):
    return (end_pos[0]-start_pos[0], end_pos[1]-start_pos[1])


def apply_translation(pos, translation):
    return (pos[0]+translation[0], pos[1]+translation[1])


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
            path1 = find_path(network, corners[0], corners[1])
            path2 = find_path(network, corners[0], corners[2])
            first_edge = path1 if len(path1) < len(path2) else path2
            if verbose:
                edge_start = first_edge[0]
                edge_end = first_edge[-1]
                print(f'The first edge goes from {edge_start} to {edge_end}.')
            grid = build_grid(network, first_edge)
            if verbose:
                for row in grid:
                    for node in row:
                        print(f'{node} ', end='')
                    print()
            current_coords = find_coordinates(grid, start_nodes + [end_node])
            if verbose:
                print(f'The starting coords of the given nodes in this grid')
                for node in current_coords:
                    print(f'{node}: {current_coords[node]}')

            transforms = transform_coordinates(given_coords)
            if verbose:
                print(f'All eight transforms of the target coords')
                for transform in transforms:
                    print(f'{transform}')

            for transform in transforms:
                grid_coords = current_coords[start_nodes[0]]
                translation = find_translation(grid_coords, transform[0])
                found_translation = True
                for index in range(len(given_coords)):
                    grid_coords = current_coords[start_nodes[index]]
                    if apply_translation(grid_coords, translation) != \
                        transform[index]:
                        found_translation = False
                        break
                if found_translation:
                    target_coords = \
                        apply_translation(current_coords[end_node],
                                          translation)
                    print(f'Candidate: {target_coords}')

    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])