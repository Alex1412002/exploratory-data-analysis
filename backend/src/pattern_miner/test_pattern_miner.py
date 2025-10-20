from apriori import test_apriori
from eclat import test_eclat
from fpgrowth import test_fpgrowth
from exhaustive_miner import test_exhaustive_miner

def test():
    # transactions = [
    #     ['pain', 'lait'],
    #     ['pain', 'couches', 'bière'],
    #     ['lait', 'couches', 'bière'],
    #     ['pain', 'lait', 'couches', 'bière'],
    #     ['pain', 'lait', 'couches'],
    #     ['pain', 'bière'],
    #     ['lait', 'bière', 'couches'],
    #     ['pain', 'lait', 'bière'],
    #     ['couches', 'bière'],
    #     ['pain', 'lait'],
    # ]

    transactions = [
        ["Bread", "Butter", "Jam"],
        ["Butter", "Coke"],
        ["Butter", "Milk"],
        ["Bread", "Butter", "Coke"],
        ["Bread", "Milk"],
        ["Butter", "Milk"],
        ["Bread", "Milk"],
        ["Bread", "Butter", "Milk", "Jam"],
        ["Bread", "Butter", "Milk"]
    ]

    #test_apriori(transactions)
    test_eclat(transactions)
    #test_fpgrowth(transactions)
    #test_exhaustive_miner(transactions)

test()