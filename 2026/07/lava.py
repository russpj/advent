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
        extends_rule = re.compile(r'extends ([A-Z]*) through ([A-Z]*)')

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
        groups = extends_rule.search(def_str)
        if groups:
            self.type = 'extends'
            self.left_operand = groups[1]
            self.right_operand = groups[2]
            print(f'extends: {self.left_operand} through {self.right_operand}')
            return

        self.type = 'unknown'
        self.error = def_str
        print(f'unknown: {self.error}')


class Rulebook:
    def __init__(self):
        self.rules = {}
        self.reverse_map = {}

    def parse_rules(self, input_file):
        rules = {}
        for line in input_file:
            (label, _, rule_str) = line.partition(' ')
            rules[label] = Rule(rule_str.strip())
        self.rules = rules


class Evaluator:
    def __init__(self, rulebook: Rulebook):
        self.rulebook = rulebook
        self.rules = rulebook.rules
        # operands maps operand labels to formula labels
        self.operands = {}
        self.find_operands()
        return

    def combine_duplicates(self):
        self.reverse_map = {}
        for rule_label in self.rules:
            rule = self.rules[rule_label]

    def add_operand(self, operand, label):
        if operand in self.operands:
            self.operands[operand].append(label)
        else:
            self.operands[operand] = [label]

    def find_operands(self):
        for label in self.rules:
            rule = self.rules[label]
            if rule.type == 'from':
                self.add_operand(rule.right_operand, label)
            if rule.type == 'between':
                self.add_operand(rule.left_operand, label)
                self.add_operand(rule.right_operand, label)
        return

    def transform_rule(self, rule_label, operand_label):
        old_rule = self.rules[rule_label]
        def_str = None
        if old_rule.type == 'from':
            old_value = old_rule.value
            if old_value[0] < 0:
                first_value = f'+{-old_value[0]}'
            else:
                first_value = f'{-old_value[0]}'
            if old_value[1] < 0:
                second_value = f'+{-old_value[1]}'
            else:
                second_value = f'{-old_value[1]}'

            def_str = f'{rule_label} is {first_value},{second_value} ' + \
                f'from {old_rule.right_operand}'

        elif old_rule.type == 'between':
            # old_rule was A is between B and C
            # new_rule is B is extended A through C
            if operand_label == old_rule.left_operand:
                #rule_label is between operand_lable and C ->
                #operand lable is extended rule_label through C
                right_operand = old_rule.right_operand
            else:
                #rule_label is between B and operand_label ->
                #operand_label is extended rule_label and B
                right_operand = old_rule.left_operand
            
            def_str = f'{rule_label} extends {rule_label} ' +\
                f'through {right_operand}'
        if def_str:
            return Rule(def_str)

    def ensure_rule(self, operand, test_label):
        if operand in self.rules:
            return
        rule_labels = self.operands[operand]
        for rule_label in rule_labels:
            if rule_label != test_label:
                new_rule = self.transform_rule(rule_label, operand)
                if new_rule:
                    self.rules[operand] = new_rule

    def eval(self, label:str) -> tuple[int, int]:
        rule = self.rules[label]
        if rule.type == 'at':
            return rule.value

        if rule.type == 'from':
            self.ensure_rule(rule.right_operand, label)
            base_value = self.eval(rule.right_operand)
            return (base_value[0]+rule.value[0], base_value[1]+rule.value[1])

        if rule.type == 'between':
            self.ensure_rule(rule.left_operand, label)
            left_value = self.eval(rule.left_operand)
            self.ensure_rule(rule.right_operand, label)
            right_value = self.eval(rule.right_operand)
            x = (left_value[0]+right_value[0])//2
            y = (left_value[1]+right_value[1])//2
            return (x, y)

        if rule.type == 'extends':
            self.ensure_rule(rule.left_operand, label)
            left_value = self.eval(rule.left_operand)
            self.ensure_rule(rule.right_operand, label)
            right_value = self.eval(rule.right_operand)
            x = 2*left_value[0] - right_value[0]
            y = 2*left_value[1] - right_value[1]
            return (x, y)

        return (0, 0)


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

    rulebook = Rulebook()

    if input_file_name:
        with open(input_file_name, 'r') as input_file:
            if verbose:
                print(f'Opened {input_file_name} for {app_name}')
            rulebook.parse_rules(input_file)

    time_start = process_time()
    for part in parts:
        print(f'Processing part {part}')
        if part == '1':
            evaluator  = Evaluator(rulebook)
            location = evaluator.eval('SHOVEL')
            print(f'The shovel location is {location}')
        if part == '2':
            evaluator  = Evaluator(rulebook)
            location = evaluator.eval('X')
            print(f'The shovel location is {location}')

    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])