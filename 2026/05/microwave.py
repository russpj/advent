#!/usr/bin/env python3

# microwave
'''Advent of code (2026) day 05 microwave'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time
from functools import partial
from sys import setrecursionlimit, getrecursionlimit


app_name = 'microwave.py'


def value_from_display(display: list) -> int:
    value = 0
    for number in display:
        value = value*10 + int(number)
    return value


def display_from_value(value: int, radix=10) -> list:
    if value == 0:
        return ['0']
    display = []
    while value > 0:
        digit = value % radix
        display.insert(0, str(digit))
        value //= radix
    return display


def add_digit(display: list, key_number: str):
    if len(display) == 1 and display[0] == '0':
        display[0] = key_number
    else:
        display.append(key_number)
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
    display[:] = [str(num) for num in octal_display]


def back_space(display: list):
    if len(display) > 1:
        display.pop()
    else:
        display[0] = '0'


def parse_button(definition: str):
    if definition[2] == ']':
        digit = definition[1]
        return partial(add_digit, key_number=digit)

    if definition[1] == '*':
        digit = definition[2]
        return partial(multiply_by, key_number=digit)

    if definition[1] == '/':
        digit = definition[2]
        return partial(divide_by, key_number=digit)

    if definition[2] == '-':
        in_digit = definition[1]
        out_digit = definition[4]
        return partial(transform_digit, in_key=in_digit, out_key=out_digit)

    if definition == '[oct]':
        return octal

    if definition == '[bksp]':
        return back_space

    return None


def parse_buttons(input_file, verbose=False) -> list:
    buttons = []
    for definitions in input_file:
        def_list = definitions.split(' ')
        for definition in def_list:
            buttons.append(parse_button(definition))
    return buttons


def get_all_values(buttons: list, display_limit: int) -> set:
    result_numbers = set()
    display = display_from_value(0)
    old_limit = getrecursionlimit()
    setrecursionlimit(10000)

    def keep_pressing_buttons(display: list,):
        if len(display) > display_limit:
            return
        value = value_from_display(display)
        if value in result_numbers:
            return
        result_numbers.add(value)
        for button in buttons:
            new_display = [digit for digit in display]
            button(new_display)
            keep_pressing_buttons(new_display)
        return

    keep_pressing_buttons(display)
    setrecursionlimit(old_limit)
    return result_numbers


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
            buttons = parse_buttons(input_file)

    time_start = process_time()

    if verbose and False:
        display = []
        buttons[0](display)
        buttons[1](display)
        print(f'81? {display}')
        buttons[3](display)
        print(f'89? {display}')
        buttons[2](display)
        print(f'44? {display}')
        buttons[4](display)
        print(f'54? {display}')
        buttons[5](display)
        print(f'5 {display}')
    
    for part in parts:
        print(f'Processing part {part}')

        if part == '1':
            result_numbers = {0}
            num_buttons = len(buttons)
            for trial in range((num_buttons+1)**3):
                presses = display_from_value(trial, num_buttons+1)
                display = display_from_value(0)
                for press in presses:
                    button = int(press)
                    if button > 0:
                        buttons[button-1](display)
                value = value_from_display(display)
                result_numbers.add(value)
            if verbose:
                print(f'Numbers: {result_numbers}')
            print(f'{len(result_numbers)} values add up to '
                  f'{sum(result_numbers)}')

        if part == '2':
            result_numbers = get_all_values(buttons, 4)
            print(f'{len(result_numbers)} values add up to '
                  f'{sum(result_numbers)}')
            
    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])