import { DatasetHeader } from "@/app/types/dataset";
import {
	AlgoAdvantage,
	AlgoAdvantages,
	AlgoButton,
	AlgoCard,
	AlgoDescription,
} from "../mining/algo-card";

interface MiningPanelProps {
	header: DatasetHeader | null;
}

const MiningPanel = ({ header }: MiningPanelProps) => {
	if (!header) {
		return (
			// faire un skeleton ici plus tard
			<div className="text-sm text-red-300">
				Impossible de charger les informations du dataset.
			</div>
		);
	}
	return (
		<div className="flex gap-4">
			<AlgoCard
				name="Apriori"
				data_type={header.data_type ?? "none"}
				expected_data_type={"transactionnel"}
			>
				<AlgoDescription>
					L'algorithme Apriori est un algorithme classique d'extraction de
					motifs fréquents dans les bases de données transactionnelles. Il
					utilise une approche itérative pour identifier les ensembles
					d'éléments fréquents en exploitant le principe selon lequel tout
					sous-ensemble d'un ensemble fréquent doit également être fréquent.
				</AlgoDescription>
				<AlgoAdvantages>
					<AlgoAdvantage>Facile à comprendre et à implémenter.</AlgoAdvantage>
					<AlgoAdvantage>
						Convient bien aux petits ensembles de données.
					</AlgoAdvantage>
				</AlgoAdvantages>
				<AlgoButton></AlgoButton>
			</AlgoCard>
			<AlgoCard
				name="Eclat"
				data_type={header.data_type ?? "none"}
				expected_data_type={"transactionnel"}
			>
				<AlgoDescription>
					L'algorithme Eclat (Equivalence Class Clustering and bottom-up Lattice
					Traversal) est une méthode efficace pour l'extraction de motifs
					fréquents dans les bases de données transactionnelles. Il utilise une
					approche basée sur les intersections de listes d'éléments pour
					identifier rapidement les ensembles d'éléments fréquents.
				</AlgoDescription>
				<AlgoAdvantages>
					<AlgoAdvantage>
						Plus rapide que Apriori pour les grands ensembles de données.
					</AlgoAdvantage>
					<AlgoAdvantage>
						Utilise moins de mémoire en évitant la génération explicite des
						candidats.
					</AlgoAdvantage>
				</AlgoAdvantages>
				<AlgoButton></AlgoButton>
			</AlgoCard>
			<AlgoCard
				name="FPGrowth"
				data_type={header.data_type ?? "none"}
				expected_data_type={"transactionnel"}
			>
				<AlgoDescription>
					L'algorithme FPGrowth (Frequent Pattern Growth) est une méthode
					efficace pour l'extraction de motifs fréquents dans les bases de
					données transactionnelles. Il utilise une structure de données appelée
					FP-tree pour compresser les données et éviter la génération explicite
					des candidats, ce qui le rend plus rapide que les algorithmes
					traditionnels comme Apriori.
				</AlgoDescription>
				<AlgoAdvantages>
					<AlgoAdvantage>
						Très efficace pour les grands ensembles de données.
					</AlgoAdvantage>
					<AlgoAdvantage>
						Évite la génération explicite des candidats, réduisant ainsi le
						temps de calcul.
					</AlgoAdvantage>
				</AlgoAdvantages>
				<AlgoButton></AlgoButton>
			</AlgoCard>
			<AlgoCard
				name="Prefix Span"
				data_type={header.data_type ?? "none"}
				expected_data_type={"sequentiel"}
			>
				<AlgoDescription>
					L'algorithme Prefix Span (Prefix-projected Sequential pattern mining)
					est une méthode efficace pour l'extraction de motifs séquentiels
					fréquents dans les bases de données séquentielles. Il utilise une
					approche basée sur la projection des séquences pour identifier
					rapidement les motifs fréquents sans générer de candidats explicites.
				</AlgoDescription>
				<AlgoAdvantages>
					<AlgoAdvantage>
						Très efficace pour les grands ensembles de données séquentielles.
					</AlgoAdvantage>
					<AlgoAdvantage>
						Évite la génération explicite des candidats, réduisant ainsi le
						temps de calcul.
					</AlgoAdvantage>
				</AlgoAdvantages>
				<AlgoButton></AlgoButton>
			</AlgoCard>
			<AlgoCard
				name="Spade"
				data_type={header.data_type ?? "none"}
				expected_data_type={"sequentiel"}
			>
				<AlgoDescription>
					L'algorithme Spade (Sequential PAttern Discovery using Equivalence
					class) est une méthode efficace pour l'extraction de motifs
					séquentiels fréquents dans les bases de données séquentielles. Il
					utilise une approche basée sur les classes d'équivalence et la
					traversée en profondeur pour identifier rapidement les motifs
					fréquents.
				</AlgoDescription>
				<AlgoAdvantages>
					<AlgoAdvantage>
						Convient bien aux ensembles de données séquentielles de taille
						moyenne à grande.
					</AlgoAdvantage>
					<AlgoAdvantage>
						Utilise une approche structurée pour réduire le nombre de candidats
						à évaluer.
					</AlgoAdvantage>
				</AlgoAdvantages>
				<AlgoButton></AlgoButton>
			</AlgoCard>
			<AlgoCard
				name="Spam"
				data_type={header.data_type ?? "none"}
				expected_data_type={"sequentiel"}
			>
				<AlgoDescription>
					L'algorithme Spam (Sequential Pattern Mining) est une méthode
					efficace pour l'extraction de motifs séquentiels fréquents dans les
					bases de données séquentielles. Il utilise une approche basée sur la
					projection des séquences et l'utilisation de structures de données
					efficaces pour identifier rapidement les motifs fréquents.	
				</AlgoDescription>
				<AlgoAdvantages>
					<AlgoAdvantage>
						Convient bien aux ensembles de données séquentielles de taille
						moyenne à grande.
					</AlgoAdvantage>
					<AlgoAdvantage>
						Utilise des structures de données efficaces pour réduire le temps
						de calcul.
					</AlgoAdvantage>
				</AlgoAdvantages>
				<AlgoButton></AlgoButton>
			</AlgoCard>
		</div>
	);
};

export default MiningPanel;
