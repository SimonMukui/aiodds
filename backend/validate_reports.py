import sys
sys.path.insert(0, r'C:\Users\Pace\Documents\AIOdds\backend')
from orchestration.reporting.report_validator import validate_report

# Validate basketball evaluation
with open(r'C:\Users\Pace\Documents\AIOdds\backend\orchestration\reporting\basketball_evaluation.md', 'r') as f:
    result = validate_report(f.read(), 'baseline_evaluation')
    print('=== BASKETBALL EVALUATION ===')
    print('Compliant:', result['overall_compliance'])
    print('Violations:', len(result['violations']))
    for v in result['violations']:
        print('  [{}] {}'.format(v['severity'], v['message']))

print()

# Validate cricket evaluation
with open(r'C:\Users\Pace\Documents\AIOdds\backend\orchestration\reporting\cricket_evaluation.md', 'r') as f:
    result = validate_report(f.read(), 'baseline_evaluation')
    print('=== CRICKET EVALUATION ===')
    print('Compliant:', result['overall_compliance'])
    print('Violations:', len(result['violations']))
    for v in result['violations']:
        print('  [{}] {}'.format(v['severity'], v['message']))

print()

# Validate volleyball evaluation
with open(r'C:\Users\Pace\Documents\AIOdds\backend\orchestration\reporting\volleyball_evaluation.md', 'r') as f:
    result = validate_report(f.read(), 'baseline_evaluation')
    print('=== VOLLEYBALL EVALUATION ===')
    print('Compliant:', result['overall_compliance'])
    print('Violations:', len(result['violations']))
    for v in result['violations']:
        print('  [{}] {}'.format(v['severity'], v['message']))