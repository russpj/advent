#!/usr/bin/env python3

# topn
'''Advent of code (2026) day 01 topn'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time
from typing import TextIO
from math import prod

app_name = 'topn.py'


def create_inventory(input_file: TextIO):
    '''Make a dictionary of the part numbers and inventory count'''
    catalog = {}
    parts = input_file.readlines()
    for part in [int(part) for part in parts]:
        if part in catalog:
            catalog[part] += 1
        else:
            catalog[part] = 1
    return catalog


def main(arguments):
    program_name = app_name
    command_line_documentation = f'{program_name} --help --verbose --part [1|2] --file [input file]'
    verbose = False
    input_file_name = ''
    parts = []

    try:
        opts, args = getopt(arguments, "hvp:f:", ("help", "verbose", "part=", "file="))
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
            catalog = create_inventory(input_file)
            inventory = list(catalog.items())
            inventory.sort(key=lambda item:item[1], reverse=False)
            if verbose:
                print(inventory)

    time_start = process_time()
    for part in parts:
        print(f'Processing part {part}')
        if part == '1':
            answer = prod([item[0] for item in inventory[-3:]])
            print(f'The product of the 3 most available item_ids is {answer}')

        if part == '2':
            answer = prod([item[0] for item in inventory[:3]])
            print(f'The product of the 3 least available item_ids is {answer}')

    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])