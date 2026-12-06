#!/usr/bin/env python3

# microwave
'''Advent of code (2026) day 05 microwave'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time


app_name = 'microwave.py'


def value_from_display(display: list) -> int:
    value = 0
    for number in display:
        value = value*10 + int(number)
    return value


def display_from_value(value: int, radix=10) -> list:
    if value == 0:
        return [0]
    display = []
    while value > 0:
        digit = value % radix
        display.insert(0, str(digit))
        value //= radix
    return display


def add_digit(display: list, number: str):
    display.append(number)
    return


def multiply_by(display: list, key_number: str):
    number = int(key_number)
    display_value = value_from_display(display)
    display_value *= number
    display[:] = display_from_value(display_value)


def divide_by(display: list, key_number: str):
    number = int(key_number)
    display_value = value_from_display(display)
    display_value //= number
    display[:] = display_from_value(display_value)

def transform_digit(display: list, in_key: str, out_key: str):
    display[:] = [out_key if char == in_key else char for char in display]


def octal(display: list):
    decimal = value_from_display(display)
    octal_display = display_from_value(decimal, 8)
    display[:] = [num for num in octal_display]


def back_space(display: list):
    display.pop()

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

    time_start = process_time()

    if verbose:
        display = []
        add_digit(display, '7')
        multiply_by(display, '5')
        print(f'35? {display}')
        transform_digit(display, '3', '6')
        print(f'65? {display}')
        divide_by(display, '9')
        print(f'7? {display}')
        multiply_by(display, '3')
        octal(display)
        print(f'25? {display}')
        back_space(display)
        print(f'2 {display}')
    
    for part in parts:
        print(f'Processing part {part}')
    if verbose:
        print('Debugging output goes here')
    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])