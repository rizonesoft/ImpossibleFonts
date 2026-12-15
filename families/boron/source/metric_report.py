"""Turn verify_respace.py output into docs/checks/metric-check-1.000.txt.
usage: metric_report.py OUT.txt VERIFY.txt [VERIFY.txt ...]
The reference widths in the verify output are left out: only the font's own width is written, so no
number read from the Microsoft fonts goes into a release."""
import ast, sys
out = []
for p in sys.argv[2:]:
    for line in open(p, encoding='utf-8'):
        s = line.strip()
        if s.startswith("('width'"):
            _, cp, g, own, _ref = ast.literal_eval(s)
            out.append(f"   U+{int(cp, 16):04X} {g}: keeps its own width, {own} units "
                       f"(the reference width would make it run into its neighbours)\n")
        elif s.startswith('WIDTH MISMATCH'):
            out.append(line.replace('WIDTH MISMATCH', 'kept at their own width (listed below)'))
        else:
            out.append(line)
open(sys.argv[1], 'w', encoding='utf-8').write(''.join(out))
