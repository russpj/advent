#!/usr/bin/env python3

# barcode
'''Advent of code (2026) day 04 barcode'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time


app_name = 'barcode.py'


def test_program(program, barcode) -> bool:
    program_counter = 0
    for color in barcode:
        instruction = program[program_counter]
        if instruction != color:
            if instruction == '?':
                program[program_counter] = color
            elif color != '?':
                return False
        program_counter += 1
        program_counter %= len(program)
    return True


def program_from_barcode(barcode: list, colors: list) -> list:
    for trial_size in range(1, len(barcode)+1):
        program = [char for char in barcode[:trial_size]]
        if test_program(program, barcode):
            break
    program[:] = [colors[0] if color == '?' else color for color in program]
    return program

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
            barcodes = []
            for line in input_file:
                barcodes.append(line.strip())

    colors = [char for char in "roygbv"]

    time_start = process_time()
    for part in parts:
        print(f'Processing part {part}')
        if part == '1':
            total_programs_size = 0
            if verbose:
                print(f'Compressing {len(barcodes)} barcodes.')
            for barcode in barcodes:
                program = program_from_barcode(barcode, colors)
                if verbose:
                    print(f'{barcode}: {program}')
                total_programs_size += len(program)
            print(f'The total size of the programs is {total_programs_size}.')

        if part == '2':
            big_barcode = ''.join(barcodes)
            program = program_from_barcode(big_barcode, colors)
            print(f'The big program size is {len(program)}')
    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])