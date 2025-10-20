"""Small Flask API exposing pattern mining algorithms to a frontend.

Endpoints:
 - GET /algorithms -> list available algorithms
 - POST /run -> run an algorithm with provided transactions and min_support

This file acts as a simple HTTP wrapper around the classes implemented in
`pattern_miner/*.py`.
"""

from flask import Flask, request, jsonify, send_from_directory
import importlib
import traceback
import os

app = Flask(__name__)

# Map public algorithm names to module + class names
ALGORITHMS = {
	'apriori': ('pattern_miner.apriori', 'Apriori'),
	'fpgrowth': ('pattern_miner.fpgrowth', 'FPGrowth'),
	'eclat': ('pattern_miner.eclat', 'Eclat'),
	'exhaustive': ('pattern_miner.exhaustive_miner', 'ExhaustiveMiner'),
}

# Serve frontend index.html from the project frontend directory so the UI and API
# share the same origin (avoids CORS issues when testing locally).
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'frontend'))


@app.route('/')
def index():
	return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/algorithms', methods=['GET'])
def list_algorithms():
	return jsonify(sorted(list(ALGORITHMS.keys())))


def _load_algorithm(name):
	if name not in ALGORITHMS:
		raise ValueError(f'Unknown algorithm: {name}')
	module_name, class_name = ALGORITHMS[name]
	mod = importlib.import_module(module_name)
	cls = getattr(mod, class_name)
	return cls


@app.route('/run', methods=['POST'])
def run_algorithm():
	try:
		payload = request.get_json(force=True)
		algo = payload.get('algorithm')
		transactions = payload.get('transactions')
		min_support = payload.get('min_support', 0.1)

		if not algo or transactions is None:
			return jsonify({'error': 'Missing `algorithm` or `transactions` in payload'}), 400

		AlgoClass = _load_algorithm(algo)

		# Instantiate algorithm (support constructor uses min_support)
		instance = AlgoClass(min_support=min_support)
		instance.fit(transactions)

		# Serialize patterns + metrics
		patterns = []
		for pattern, metrics in instance.get_patterns_metrics():
			patterns.append({
				'pattern': list(pattern),
				'support': metrics['support'],
				'couverture': metrics['couverture'],
				'longueur': metrics['longueur'],
				'confidence': metrics['confidence'],
				'lift': metrics['lift'],
			})

		# Sort patterns by support descending then by length
		patterns.sort(key=lambda p: (-p['support'], -p['longueur']))

		return jsonify({
			'algorithm': algo,
			'n_transactions': instance.number_transactions,
			'min_support': min_support,
			'patterns': patterns,
		})
	except Exception as e:
		tb = traceback.format_exc()
		return jsonify({'error': str(e), 'traceback': tb}), 500


if __name__ == '__main__':
	# Run development server on port 5000
	app.run(host='0.0.0.0', port=5000, debug=True)

