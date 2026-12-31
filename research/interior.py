import ast
import validate as v
v.gain=v.R(529243)/100000
v.seeds=[ast.literal_eval(line) for line in open('research/interior_seeds.log')]
if len(v.seeds)!=2: raise ArithmeticError()
import expanded
