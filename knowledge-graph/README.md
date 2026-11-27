# Grafo matematico

graph.json contiene nodi tipati, riferimenti bibliografici verificati e archi diretti. Il sottografo dimostrativo ha direzione **conclusione → premessa** e usa DEPENDS_ON e REQUIRES. La chiusura transitiva dichiarata deve essere aciclica. Un'ipotesi esterna che compare in un antenato va dichiarata anche dal discendente. Gli assiomi del kernel hanno nodi distinti dalle ipotesi specifiche del problema.

VERIFIED_BY collega a un artefatto verificabile; INVALIDATES collega un testimone a un enunciato. GENERALIZES, SPECIALIZES, IMPLIES, EQUIVALENT_TO e CONTRADICTS sono annotazioni matematiche di relazione. Il motore non le tratta come derivazioni da usare senza prova ed evita di rendere una coppia di equivalenze un ciclo dimostrativo. I reference_ids offrono la bibliografia contestuale di ogni enunciato. Una fonte usata come premessa matematica esplicita è un nodo distinto nella catena di dipendenze.
