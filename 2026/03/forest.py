#!/usr/bin/env python3

# forest
'''Advent of code (2026) day 03 forest'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time


app_name = 'forest.py'


def build_forest(input_file):
    forest = []
    for row in input_file:
        row = row.strip()
        tree_row = [True if char == '#' else False for char in row]
        forest.append(tree_row)
    return forest


def count_squares_from(forest, rowUL, colUL, drUR, dcUR) -> int:
    rowUR = rowUL + drUR
    colUR = colUL + dcUR
    rowLL = rowUL + dcUR
    colLL = colUL - drUR
    rowLR = rowLL + drUR
    colLR = colLL + dcUR
    if colLL >= 0 and rowLR < len(forest) and colUR < len(forest[rowUR]):
        if forest[rowUR][colUR] and \
                forest[rowLL][colLL] and \
                forest[rowLR][colLR]:
            return 1        
    return 0


def count_squares(forest, all_angles=False) -> int:
    count = 0
    num_rows = len(forest)
    for row_index in range(num_rows):
        num_cols = len(forest[row_index])
        for col_index in range(num_cols):
            if not forest[row_index][col_index]:
                continue
            if all_angles:
                side_limit = max(num_cols-col_index, num_rows-row_index)
                for side in range(1, side_limit):
                    for offset in range(side):
                        count += count_squares_from(forest, 
                                                    row_index, 
                                                    col_index, 
                                                    offset, 
                                                    side-offset)
            else:
                side_limit = min(num_cols-col_index, num_rows-row_index)
                for side in range(1, side_limit):
                    count += count_squares_from(forest, 
                                                row_index, 
                                                col_index, 
                                                0, 
                                                side)
    return count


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
            forest = build_forest(input_file)

    time_start = process_time()
    for part in parts:
        print(f'Processing part {part}')
        if part == '1':
            num_squares = count_squares(forest)
            print(f'We found {num_squares} squares in the forest')

        if part == '2':
            num_squares = count_squares(forest, all_angles=True)
            print(f'We found {num_squares} squares in the forest')

    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])