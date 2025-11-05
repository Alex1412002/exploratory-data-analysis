import { Card } from "../ui/card";

const Goal = () => {
	return (
		<div className="w-full max-w-2xl mx-auto">
			<Card className="mt-4 mb-4 bg-slate-100/10 border-none">
				<div className="p-4">
					<h4 className="text-sm font-semibold mb-2">But du Pattern Mining</h4>
					<p className="text-xs text-muted-foreground mb-3">
						Le pattern mining vise à détecter des motifs fréquents ou
						intéressants dans vos séries temporelles ou jeux de données. Ces
						motifs aident à comprendre le comportement, repérer des anomalies,
						ou extraire des règles significatives pour des analyses ultérieures.
					</p>

					<h4 className="text-sm font-semibold mb-2">Sampling</h4>
					<p className="text-xs text-muted-foreground">
						Le sampling consiste à extraire un sous-ensemble représentatif des
						données (échantillonnage) pour accélérer les étapes d'exploration et
						de test de méthodes de pattern mining. Il réduit le coût
						calculatoire tout en conservant la diversité des motifs présents
						dans l'ensemble.
					</p>
				</div>
			</Card>
		</div>
	);
};

export default Goal;
