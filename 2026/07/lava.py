#!/usr/bin/env python3

# lava
'''Advent of code (2026) day 07 lava'''


from sys import stdin, stdout, stderr, argv
from getopt import getopt, GetoptError
from time import process_time
import re


app_name = 'lava.py'


class Rule:
    def __init__(self, def_str: (str | None), 
                 type=None, 
                 value=None, 
                 left_operand=None, 
                 right_operand=None,
                 verbose = False):
        self.verbose = verbose
        if def_str:
            self.parse_rule_str(def_str)
        elif type == 'from':
            self.type = 'from'
            self.value = value
            self.right_operand = right_operand
        elif type == 'between':
            self.type = 'between'
            self.left_operand = left_operand
            self.right_operand = right_operand
        elif type == 'extends':
            self.type = 'extends'
            self.left_operand = left_operand
            self.right_operand = right_operand
        return

    def __str__(self) -> str:
        if self.type == 'at' and self.value:
            return f' is at {self.value[0]},{self.value[1]}'
        elif self.type == 'from' and self.value and self.right_operand:
            value = (self.value[0], self.value[1])
            return f' is {value[0]:+},{value[1]:+} from {self.right_operand}'
        elif self.type == 'between' and \
                self.left_operand and \
                self.right_operand:
            return f' is between {self.left_operand} and {self.right_operand}'
        elif self.type == 'extends' and \
                self.left_operand and \
                self.right_operand:
            return f' extends {self.left_operand} through {self.right_operand}'
        return ''

    def __eq__(self, other) -> bool:
        return str(self) == str(other)

    def parse_rule_str(self, def_str: str):
        at_rule = re.compile(r'is at (\d*),(\d*)')
        from_rule = re.compile(r'is ([+-]\d*),([+-]\d*) from ([A-Z]*)')
        between_rule = re.compile(r'is between ([A-Z]*) and ([A-Z]*)')
        extends_rule = re.compile(r'extends ([A-Z]*) through ([A-Z]*)')

        groups = at_rule.search(def_str)
        if groups:
            self.type = 'at'
            self.value = (int(groups[1]), int(groups[2]))
            if self.verbose:
                print(f'at: {self.value}')
            return
        groups = from_rule.search(def_str)
        if groups:
            self.type = 'from'
            self.value = (int(groups[1]), int(groups[2]))
            self.right_operand = groups[3]
            if self.verbose: 
                print(f'from: {self.value} plus {self.right_operand}')
            return
        groups = between_rule.search(def_str)
        if groups:
            self.type = 'between'
            self.left_operand = groups[1]
            self.right_operand = groups[2]
            if self.verbose:
                print(f'between: {self.left_operand} and {self.right_operand}')
            return
        groups = extends_rule.search(def_str)
        if groups:
            self.type = 'extends'
            self.left_operand = groups[1]
            self.right_operand = groups[2]
            if self.verbose:
                print(f'extends: {self.left_operand} through {self.right_operand}')
            return

        self.type = 'unknown'
        self.error = def_str
        if self.verbose:
            print(f'unknown: {self.error}')


class Rulebook:
    def __init__(self):
        self.rules = {}
        self.reverse_map = {}
        self.constants = {}
        self.labels = {}

    def parse_rules(self, input_file):
        self.rules = {}
        for line in input_file:
            (label, _, rule_str) = line.partition(' ')
            '''
            if rule_str in self.reverse_map:
                old_rule_label = self.reverse_map[rule_str]
                rule_str = f' is +0, +0 from {old_rule_label}'
            else:
                self.reverse_map[rule_str] = label
            '''
            rule = Rule(rule_str.strip())
            if rule.type == 'at':
                self.constants[label] = rule.value
            self.add_rule(label, rule)
            self.transform_rule(label, rule)
        self.find_duplicate_rules()

    def check_string(self, 
                     map:dict, 
                     rule:Rule, 
                     label:str) -> bool:
        added_rule = False
        rule_string = str(rule)
        if rule_string in map:
            for other_label in list(map[rule_string]):
                added_rule = self.add_equals(label, other_label)
            map[rule_string].append(label)
        else:
            map[rule_string] = [label]
        return added_rule

    def find_duplicate_rules(self) -> bool:
        added_rule = False
        reverse_map = {}
        for label in list(self.rules):
            for rule in list(self.rules[label]):
                if self.check_string(reverse_map, rule, label):
                    added_rule = True
                if rule.type == 'between':
                    rule = Rule(def_str=None,
                                type = 'between',
                                left_operand=rule.right_operand,
                                right_operand=rule.left_operand)
                    if self.check_string(reverse_map, rule, label):
                        added_rule = True
        return added_rule

    def add_equals(self, label, other_label) -> bool:
        added_rule = False
        new_rule = Rule(def_str=None, 
                        type='from', 
                        value=(0,0), 
                        right_operand=other_label)
        added_rule = self.add_rule(label, new_rule)
        if self.transform_rule(label, new_rule):
            added_rule = True
        return added_rule

    def transform_rule(self, old_label: str, rule: Rule) -> bool:
        added_rule = False
        if rule.type == 'from' and rule.value:
            new_label = rule.right_operand
            new_value = (-rule.value[0], -rule.value[1])
            new_rule = Rule(def_str=None, 
                            type='from', 
                            value=new_value,
                            right_operand=old_label)
            if new_label and new_rule:
                added_rule = self.add_rule(new_label, new_rule)
        elif rule.type == 'between' and rule.left_operand and rule.right_operand:
            new_rule = Rule(def_str=None,
                            type='extends', 
                            left_operand=old_label,
                            right_operand=rule.right_operand)
            if rule.left_operand and new_rule:
                added_rule = self.add_rule(rule.left_operand, new_rule)
            new_rule = Rule(def_str=None,
                            type='extends',
                            left_operand=old_label,
                            right_operand=rule.left_operand)
            if rule.right_operand and new_rule:
                if self.add_rule(rule.right_operand, new_rule):
                    added_rule = True
        return added_rule

    def get_constant(self, label):
        if label in self.constants:
            return self.constants[label]
        else:
            return None

    def add_rule(self, label:str, rule: Rule) -> bool:
        if label in self.rules:
            if rule in self.rules[label]:
                return False
            else: 
                self.rules[label].append(rule)
        else:
            self.rules[label] = [rule]
        self.process_dependents(rule, label)
        return True

    def process_dependents(self, rule:Rule, label:str) -> None:
        if rule.type == 'at':
            self.add_dependents(label, label, rule)
        elif rule.type == 'from':
            if rule.right_operand:
                self.add_dependents(rule.right_operand, label, rule)
        elif rule.type == 'between' or rule.type == 'extends':
            if rule.left_operand:
                self.add_dependents(rule.left_operand, label, rule)
            if rule.right_operand:
                self.add_dependents(rule.right_operand, label, rule)

    def add_dependents(self, this_label:str, dependent: str, rule:Rule) -> None:
        if this_label in self.labels:
            self.labels[this_label].append((dependent, rule))
        else:
            self.labels[this_label] = [(dependent, rule)]

    def combine_from_rules(self) -> bool:
        combined = False
        for label in list(self.rules):
            from_rules = [r for r in self.rules[label] if r.type == 'from']
            sorted_rules = sorted(from_rules, key=lambda r:r.right_operand)
            for first_index in range(0, len(sorted_rules)-1):
                for second_index in range(first_index+1, len(sorted_rules)):
                    first_rule = sorted_rules[first_index]
                    second_rule = sorted_rules[second_index]
                    new_label = first_rule.right_operand   
                    new_offset = (second_rule.value[0] - first_rule.value[0], \
                        second_rule.value[1] - first_rule.value[1])
                    new_rule = Rule(None,
                                    type='from',
                                    value=new_offset,
                                    right_operand=second_rule.right_operand)
                    combined = self.add_rule(new_label, new_rule) | combined
                    combined = self.transform_rule(new_label, new_rule) |\
                        combined
        return combined


class Evaluator:
    def __init__(self, rulebook: Rulebook):
        self.rulebook = rulebook
        self.rules = rulebook.rules
        # operands maps operand labels to formula labels
        self.operands = {}
        self.find_operands()
        return

    def add_operand(self, operand, label):
        if operand in self.operands:
            self.operands[operand].append(label)
        else:
            self.operands[operand] = [label]

    def find_operands(self):
        for label in self.rules:
            for rule in self.rules[label]:
                if rule.type == 'from':
                    self.add_operand(rule.right_operand, label)
                if rule.type == 'between':
                    self.add_operand(rule.left_operand, label)
                    self.add_operand(rule.right_operand, label)
        return

    def reduce_rules(self)->bool:
        added_constant = False
        for label in list(self.rules):
            for rule in self.rules[label]:
                value = self.eval(rule)
                if value:
                    if label not in self.rulebook.constants:
                        self.rulebook.constants[label] = value
                        added_constant = True
        added_rule = self.rulebook.find_duplicate_rules()
        combined_rule = self.rulebook.combine_from_rules()
        return added_constant or added_rule or combined_rule

    def eval(self, rule:Rule) -> (tuple[int, int] | None):
        if rule.type == 'at':
            return rule.value

        if rule.type == 'from':
            if rule.value:
                base_value = self.rulebook.get_constant(rule.right_operand)
                if base_value:
                    return (base_value[0]+rule.value[0], 
                            base_value[1]+rule.value[1])

        elif rule.type == 'between':
            left_value = self.rulebook.get_constant(rule.left_operand)
            right_value = self.rulebook.get_constant(rule.right_operand)
            if left_value and right_value:
                x = (left_value[0]+right_value[0])//2
                y = (left_value[1]+right_value[1])//2
                return (x, y)

        if rule.type == 'extends':
            left_value = self.rulebook.get_constant(rule.left_operand)
            right_value = self.rulebook.get_constant(rule.right_operand)
            if left_value and right_value:
                x = 2*left_value[0] - right_value[0]
                y = 2*left_value[1] - right_value[1]
                return (x, y)

        return None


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
            print(f'There are {len(rulebook.labels)} total labels.')

    time_start = process_time()
    evaluator = Evaluator(rulebook)
    while evaluator.reduce_rules():
        if verbose:
            labels_count = len(rulebook.labels)
            const_count = len(evaluator.rulebook.constants)
            print(f'labels: {labels_count}, constants: {const_count}')
    if verbose:
        count_labels = len(rulebook.labels)
        count_constants = len(rulebook.constants)
        if count_labels > count_constants:
            unknowns = count_labels-count_constants
            print(f'There are still {unknowns} unknown labels')
            for label in rulebook.labels:
                print(f'{label}: ', end='')
                if label in rulebook.constants:
                    print(f'{rulebook.constants[label]}')
                else:
                    print()
                for rule in rulebook.rules[label]:
                    print(f'        {label}{rule}')
                for dependent in rulebook.labels[label]:
                    print(f'        {dependent[0]}{dependent[1]}')

    constants = evaluator.rulebook.constants

    for part in parts:
        print(f'Processing part {part}')
        target = ''
        if part == '1':
            target = 'SHOVEL'
        if part == '2':
            target = 'X'
        if target in constants:
            print(f'The {target} location is {constants['SHOVEL']}')
        else:
            print(f'{target} was not found')

    time_end = process_time()
    print(f'Time taken: {time_end - time_start} seconds.')

    return


if __name__ == '__main__':
    if len(argv[1:]) == 0:
        command_line = input(f'enter command line for {app_name}: ')
        argv.extend(command_line.split())
    main(argv[1:])