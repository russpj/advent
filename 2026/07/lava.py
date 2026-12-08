#!/usr/bin/env python3

# lava
'''Advent of code (2026) day 07 lava'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time
import re


app_name = 'lava.py'


class Rule:
    def __init__(self, def_str: str):
        self.parse_rule_str(def_str)
        return

    def parse_rule_str(self, def_str: str):
        at_rule = re.compile(r'is at (\d*),(\d*)')
        from_rule = re.compile(r'is ([+-]\d*),([+-]\d*) from ([A-Z]*)')
        between_rule = re.compile(r'is between ([A-Z]*) and ([A-Z]*)')

        groups = at_rule.search(def_str)
        if groups:
            self.type = 'at'
            self.value = (int(groups[1]), int(groups[2]))
            print(f'at: {self.value}')
            return
        groups = from_rule.search(def_str)
        if groups:
            self.type = 'from'
            self.value = (int(groups[1]), int(groups[2]))
            self.right_operand = groups[3]
            print(f'from: {self.value} plus {self.right_operand}')
            return
        groups = between_rule.search(def_str)
        if groups:
            self.type = 'between'
            self.left_operand = groups[1]
            self.right_operand = groups[2]
            print(f'between: {self.left_operand} and {self.right_operand}')
            return

        self.type = 'unknown'
        self.error = def_str
        print(f'unknown: {self.error}')


class Evaluator:
    def __init__(self, rules: dict[str, Rule]):
        self.rules = rules
        return

    def eval(self, label:str) -> tuple[int, int]:
        rule = self.rules[label]
        if rule.type == 'at':
            return rule.value

        if rule.type == 'from':
            base_value = self.eval(rule.right_operand)
            return (base_value[0]+rule.value[0], base_value[1]+rule.value[1])

        if rule.type == 'between':
            left_value = self.eval(rule.left_operand)
            right_value = self.eval(rule.right_operand)
            x = (left_value[0]+right_value[0])//2
            y = (left_value[1]+right_value[1])//2
            return (x, y)

        return None


def parse_rules(input_file) -> dict[str, Rule]:
    rules = {}
    for line in input_file:
        (label, _, rule_str) = line.partition(' ')
        rules[label] = Rule(rule_str.strip())
    return rules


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
            rules = parse_rules(input_file)

    time_start = process_time()
    for part in parts:
        print(f'Processing part {part}')
        if part == '1':
            evaluator  = Evaluator(rules)
            location = evaluator.eval('SHOVEL')
            print(f'The shovel location is {location}')

    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])