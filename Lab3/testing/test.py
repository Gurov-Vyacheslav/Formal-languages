import random

class CFGrammar:
    def __init__(self, filename, nonterminal_type='single'):
        self.nonterminal_type = nonterminal_type
        self.rules = {} 
        self.start_symbol = None
        self._read_grammar(filename)
    
    def _read_grammar(self, filename):
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if '->' not in line:
                continue
                
            left, right = line.split('->', 1)
            left = left.strip()
            right = right.strip()
            
            if right == 'ε':
                right_parts = ()
            else:
                right_parts = []
                i = 0
                while i < len(right):
                    if right[i] == ' ':
                        i += 1
                        continue
                    
                    if self.nonterminal_type == 'brackets' and right[i] == '<':
                        end = right.find('>', i)
                        if end != -1:
                            symbol = right[i:end+1]
                            right_parts.append(symbol)
                            i = end + 1
                        else:
                            raise ValueError(f"Неправильный формат нетерминала в правой части: {right}")
                    else:
                        symbol = right[i]
                        right_parts.append(symbol)
                        i += 1
                
                right_parts = tuple(right_parts)
            
            if left not in self.rules:
                self.rules[left] = []
            self.rules[left].append(right_parts)
            
            if self.start_symbol is None:
                self.start_symbol = left
    
    def is_terminal(self, symbol):
        if symbol == 'ε' or symbol == '':
            return True
        return symbol in ['a', 'b']
    
    def is_nonterminal(self, symbol):
        if self.nonterminal_type == 'brackets':
            return symbol.startswith('<') and symbol.endswith('>')
        else:
            return symbol.isupper() and len(symbol) == 1
    
    def parse_word(self, word):
        n = len(word)
        
        chart = [set() for _ in range(n + 1)]
        
        start_rule = (self.start_symbol + "'", (self.start_symbol,), 0, 0)
        chart[0].add(start_rule)
        for i in range(n + 1):
            changed = True
            while changed:
                changed = False
                
                new_states = []
                
                for state in list(chart[i]):  
                    left, right, dot, start = state
                    
                    if dot == len(right):
                        for prev_state in list(chart[start]):  
                            prev_left, prev_right, prev_dot, prev_start = prev_state
                            if prev_dot < len(prev_right) and prev_right[prev_dot] == left:
                                new_state = (prev_left, prev_right, prev_dot + 1, prev_start)
                                new_states.append(new_state)
                    else:
                        next_symbol = right[dot]
                        
                        if self.is_terminal(next_symbol):
                            if next_symbol == 'ε' or next_symbol == '':
                                new_state = (left, right, dot + 1, start)
                                new_states.append(new_state)
                            elif i < n and next_symbol == word[i]:
                                new_state = (left, right, dot + 1, start)
                                if new_state not in chart[i + 1]:
                                    chart[i + 1].add(new_state)
                                    changed = True 
                        else:
                            if next_symbol in self.rules:
                                for production in self.rules[next_symbol]:
                                    new_state = (next_symbol, production, 0, i)
                                    new_states.append(new_state)
                
                for new_state in new_states:
                    if new_state not in chart[i]:
                        chart[i].add(new_state)
                        changed = True
        
        for state in chart[n]:
            left, right, dot, start = state
            if left == self.start_symbol + "'" and dot == len(right) and start == 0:
                return True
        
        return False
    
    def print_grammar(self):
        print("Грамматика:")
        for left in self.rules:
            for right in self.rules[left]:
                right_str = ' '.join(right) if right else 'ε'
                print(f"{left} -> {right_str}")
        print(f"Стартовый нетерминал: {self.start_symbol}")



def main():
    grammar1 = CFGrammar('grammar.txt', nonterminal_type='single')
    grammar2 = CFGrammar('LL(1).txt', nonterminal_type='brackets') 
    grammar3 = CFGrammar('LR(0).txt', nonterminal_type='brackets') 
    
    words = []
    for _ in range(15):
        length = random.randint(0, 15)
        word = ''.join(random.choice(['a', 'b']) for _ in range(length))
        words.append(word)
    
    mismatches = False
    
    for word in words:
        r1 = grammar1.parse_word(word)
        r2 = grammar2.parse_word(word)
        r3 = grammar3.parse_word(word)
        
        if not (r1 == r2 == r3):
            print(f"\n  Несовпадение для слова '{word}':")
            print(f"  grammar: {r1}")
            print(f"  LL(1): {r2}")
            print(f"  LR(0): {r3}\n")
            mismatches = True
        else:
            print(f"Слово '{word}': {r1}")
    
    if not mismatches:
        print("Для всех слов результаты всех грамматик совпадают")

if __name__ == "__main__":
    main()