from unittest.mock import patch

import pandas as pd
import pytest
from src.api.error_codes import (
    SequentialInvalidMinSupportError,
    TransactionalInvalidMinSupportError,
)
from src.mining.base import SequentialMiner, TransactionalMiner


class TestTransactionalMinerPrepareDataset:
    """
    Tests for TransactionalMiner._prepare_dataset() method
    """

    @pytest.fixture
    def simple_dataframe(self):
        """
        Simple DataFrame with items column
        """
        return pd.DataFrame(
            {
                "items": [
                    ["a", "b", "c"],
                    ["a", "c"],
                    ["b", "d"],
                    ["a", "b", "d"],
                ]
            }
        )

    def test_prepare_dataset_returns_list(self, simple_dataframe):
        """
        Test that _prepare_dataset returns a list
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(simple_dataframe)

        assert isinstance(result, list)
        assert len(result) == 4

    def test_prepare_dataset_converts_to_sets(self, simple_dataframe):
        """
        Test that each transaction is converted to a set
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(simple_dataframe)

        assert all(isinstance(transaction, set) for transaction in result)

    def test_prepare_dataset_preserves_items(self, simple_dataframe):
        """
        Test that items are correctly preserved in sets
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(simple_dataframe)

        assert result[0] == {"a", "b", "c"}
        assert result[1] == {"a", "c"}
        assert result[2] == {"b", "d"}
        assert result[3] == {"a", "b", "d"}

    def test_prepare_dataset_handles_duplicates(self):
        """
        Test that sets remove duplicate items within a transaction
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "items": [
                    ["a", "b", "a", "c"],
                    ["x", "x", "y"],
                ]
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == {"a", "b", "c"}
        assert result[1] == {"x", "y"}

    def test_prepare_dataset_empty_transactions(self):
        """
        Test handling of empty transactions
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "items": [
                    ["a", "b"],
                    [],
                    ["c"],
                ]
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == {"a", "b"}
        assert result[1] == set()
        assert result[2] == {"c"}

    def test_prepare_dataset_with_numbers(self):
        """
        Test with numeric items
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "items": [
                    [1, 2, 3],
                    [2, 3, 4],
                    [1, 4],
                ]
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == {1, 2, 3}
        assert result[1] == {2, 3, 4}
        assert result[2] == {1, 4}

    def test_prepare_dataset_with_mixed_types(self):
        """
        Test with mixed item types
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "items": [
                    ["a", 1, "b"],
                    [2, "c", 3],
                ]
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == {"a", 1, "b"}
        assert result[1] == {2, "c", 3}


class TestTransactionalMinerValidation:
    """
    Tests for TransactionalMiner input validation
    """

    @pytest.fixture
    def sample_dataframe(self):
        """
        Sample DataFrame for fit tests
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["a", "b"],
                    ["a", "b", "c"],
                    ["a", "c"],
                    ["b", "c"],
                ],
            }
        )

    def test_fit_validates_min_support_positive(self, sample_dataframe):
        """
        Test that min_support must be greater than 0
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0)

        with pytest.raises(TransactionalInvalidMinSupportError):
            with patch.object(miner, "_mine", return_value=[]):
                miner.fit(sample_dataframe)

    def test_fit_validates_min_support_negative(self, sample_dataframe):
        """
        Test that negative min_support raises error
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=-0.5)

        with pytest.raises(TransactionalInvalidMinSupportError):
            with patch.object(miner, "_mine", return_value=[]):
                miner.fit(sample_dataframe)

    def test_fit_validates_integer_support(self, sample_dataframe):
        """
        Test that min_support >= 1 must be integer
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=2.5)

        with pytest.raises(TransactionalInvalidMinSupportError):
            with patch.object(miner, "_mine", return_value=[]):
                miner.fit(sample_dataframe)

    def test_fit_accepts_valid_integer_support(self, sample_dataframe):
        """
        Test that integer min_support >= 1 is accepted
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=2)

        with patch("src.utils.patterns_utils.TransactionalPattern"):
            result = miner.fit(sample_dataframe)
            assert isinstance(result, list)

    def test_fit_accepts_relative_support(self, sample_dataframe):
        """
        Test that relative support (0 < min_support < 1) is accepted
        """

        class TestMiner(TransactionalMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0.5)

        with patch("src.utils.patterns_utils.TransactionalPattern"):
            result = miner.fit(sample_dataframe)
            assert isinstance(result, list)


class TestSequentialMinerPrepareDataset:
    """
    Tests for SequentialMiner._prepare_dataset() method
    """

    @pytest.fixture
    def simple_dataframe(self):
        """
        Simple DataFrame with items column
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("a",), ("b",), ("c",)],
                    [("a",), ("c",)],
                    [("b",), ("d",)],
                    [("a",), ("b",), ("d",)],
                ],
            }
        )

    def test_prepare_dataset_returns_list(self, simple_dataframe):
        """
        Test that _prepare_dataset returns a list
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(simple_dataframe)

        assert isinstance(result, list)
        assert len(result) == 4

    def test_prepare_dataset_converts_to_lists(self, simple_dataframe):
        """
        Test that each sequence is converted to a list
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(simple_dataframe)

        assert all(isinstance(sequence, list) for sequence in result)

    def test_prepare_dataset_preserves_order(self, simple_dataframe):
        """
        Test that sequence order is preserved
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(simple_dataframe)

        assert result[0] == [("a",), ("b",), ("c",)]
        assert result[1] == [("a",), ("c",)]
        assert result[2] == [("b",), ("d",)]
        assert result[3] == [("a",), ("b",), ("d",)]

    def test_prepare_dataset_keeps_duplicates(self):
        """
        Test that lists keep duplicate items in sequence
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("a",), ("b",), ("a",), ("c",)],
                    [("x",), ("x",), ("y",)],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [("a",), ("b",), ("a",), ("c",)]
        assert result[1] == [("x",), ("x",), ("y",)]

    def test_prepare_dataset_empty_sequences(self):
        """
        Test handling of empty sequences
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",)],
                    [],
                    [("c",)],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [("a",), ("b",)]
        assert result[1] == []
        assert result[2] == [("c",)]

    def test_prepare_dataset_with_numbers(self):
        """
        Test with numeric items
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [(1,), (2,), (3,)],
                    [(2,), (3,), (4,)],
                    [(1,), (4,)],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [(1,), (2,), (3,)]
        assert result[1] == [(2,), (3,), (4,)]
        assert result[2] == [(1,), (4,)]

    def test_prepare_dataset_preserves_sequence_structure(self):
        """
        Test that sequence structure is maintained
        """
        from src.mining.base import SequentialMiner

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("x",), ("y",), ("x",), ("z",), ("x",)],
                    [("a",), ("b",), ("a",)],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)
        print(result)

        assert result[0] == [("x",), ("y",), ("x",), ("z",), ("x",)]
        assert result[1] == [("a",), ("b",), ("a",)]


class TestSequentialMinerWithItemsets:
    """
    Tests for SequentialMiner with itemset structures like (("A"), ("B", "C"), ("D"))
    """

    def test_prepare_dataset_with_single_item_tuples(self):
        """
        Test sequences with single-item tuples like (("A"), ("B"), ("C"))
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("A",), ("B",), ("C",)],
                    [("A",), ("C",)],
                    [("B",), ("D",)],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [("A",), ("B",), ("C",)]
        assert result[1] == [("A",), ("C",)]
        assert result[2] == [("B",), ("D",)]

    def test_prepare_dataset_with_multi_item_tuples(self):
        """
        Test sequences with multi-item tuples like (("A"), ("B", "C"), ("D"))
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("A",), ("B", "C"), ("D",)],
                    [("A",), ("B", "C")],
                    [("B", "C"), ("D",)],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [("A",), ("B", "C"), ("D",)]
        assert result[1] == [("A",), ("B", "C")]
        assert result[2] == [("B", "C"), ("D",)]

    def test_prepare_dataset_with_complex_itemsets(self):
        """
        Test sequences with various itemset sizes
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("A",), ("B", "C", "D"), ("E",), ("F", "G")],
                    [("A", "B"), ("C",)],
                    [("X", "Y", "Z")],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [("A",), ("B", "C", "D"), ("E",), ("F", "G")]
        assert result[1] == [("A", "B"), ("C",)]
        assert result[2] == [("X", "Y", "Z")]

    def test_prepare_dataset_preserves_itemset_order(self):
        """
        Test that order within itemsets is preserved
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("Z", "Y", "X"), ("C", "B", "A")],
                    [("3", "2", "1")],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [("Z", "Y", "X"), ("C", "B", "A")]
        assert result[1] == [("3", "2", "1")]

    def test_prepare_dataset_empty_itemsets(self):
        """
        Test handling of empty itemsets
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("A",), (), ("B",)],
                    [(), ("X",)],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [("A",), (), ("B",)]
        assert result[1] == [(), ("X",)]

    def test_prepare_dataset_mixed_tuple_and_string(self):
        """Test mixed representation with both tuples and strings"""
        from src.mining.base import SequentialMiner

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "items": [
                    [("A", "B"), ("C",), ("D",)],
                    [("X",), ("Y", "Z")],
                ]
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [("A", "B"), ("C",), ("D",)]
        assert result[1] == [("X",), ("Y", "Z")]

    def test_prepare_dataset_with_numeric_itemsets(self):
        """Test itemsets with numeric values"""
        from src.mining.base import SequentialMiner

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [[1], [2, 3], [4]],
                    [[1, 2], [3, 4, 5]],
                    [[10, 20, 30]],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        assert result[0] == [(1,), (2, 3), (4,)]
        assert result[1] == [(1, 2), (3, 4, 5)]
        assert result[2] == [(10, 20, 30)]

    def test_prepare_dataset_nested_structure_types(self):
        """Test that nested structure types are preserved as-is"""
        from src.mining.base import SequentialMiner

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [["login"], ["browse", "search"], ["purchase"]],
                    [["login"], ["logout"]],
                ],
            }
        )
        miner = TestMiner(min_support=0.5)
        result = miner._prepare_dataset(df)

        # Verify the exact structure is maintained
        assert isinstance(result[0], list)
        assert isinstance(result[0][0], tuple)
        assert isinstance(result[0][1], tuple)
        assert result[0][0] == ("login",)
        assert result[0][1] == ("browse", "search")
        assert result[0][2] == ("purchase",)


class TestSequentialMinerValidation:
    """
    Tests for SequentialMiner input validation
    """

    @pytest.fixture
    def sample_dataframe(self):
        """
        Sample DataFrame for fit tests
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["a", "b"],
                    ["a", "b", "c"],
                    ["a", "c"],
                    ["b", "c"],
                ],
            }
        )

    def test_fit_validates_min_support_positive(self, sample_dataframe):
        """
        Test that min_support must be greater than 0
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0)

        with pytest.raises(SequentialInvalidMinSupportError):
            with patch.object(miner, "_mine", return_value=[]):
                miner.fit(sample_dataframe)

    def test_fit_validates_min_support_negative(self, sample_dataframe):
        """
        Test that negative min_support raises error
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=-0.5)

        with pytest.raises(SequentialInvalidMinSupportError):
            with patch.object(miner, "_mine", return_value=[]):
                miner.fit(sample_dataframe)

    def test_fit_validates_integer_support(self, sample_dataframe):
        """
        Test that min_support >= 1 must be integer
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=2.5)

        with pytest.raises(SequentialInvalidMinSupportError):
            with patch.object(miner, "_mine", return_value=[]):
                miner.fit(sample_dataframe)

    def test_fit_accepts_valid_integer_support(self, sample_dataframe):
        """
        Test that integer min_support >= 1 is accepted
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=2)

        with patch("src.mining.base.SequentialPattern"):
            result = miner.fit(sample_dataframe)
            assert isinstance(result, list)

    def test_fit_accepts_relative_support(self, sample_dataframe):
        """
        Test that relative support (0 < min_support < 1) is accepted
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        miner = TestMiner(min_support=0.5)

        with patch("src.mining.base.SequentialPattern"):
            result = miner.fit(sample_dataframe)
            assert isinstance(result, list)


class TestSequentialMinerRealWorldScenarios:
    """Real-world scenario tests for sequential mining with itemsets"""

    def test_web_clickstream_analysis(self):
        """
        Test with web clickstream data where simultaneous actions are in itemsets
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    [["homepage"], ["product1", "product2"], ["cart"], ["checkout"]],
                    [["homepage"], ["search"], ["product1"], ["cart"]],
                    [["homepage"], ["product1", "product2"], ["cart"]],
                ],
            }
        )

        miner = TestMiner(min_support=2)
        result = miner._prepare_dataset(df)

        assert len(result) == 3
        assert result[0][0] == ("homepage",)
        assert result[0][1] == ("product1", "product2")
        assert result[0][2] == ("cart",)
        assert result[0][3] == ("checkout",)
        assert result[2][1] == ("product1", "product2")

    def test_shopping_basket_sequences(self):
        """
        Test with shopping sequences where items bought together form itemsets
        """

        class TestMiner(SequentialMiner):
            def _mine(self, dataset, min_support):
                return []

        df = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    [["bread", "milk"], ["eggs"], ["butter", "cheese", "yogurt"]],
                    [["bread"], ["milk", "eggs"]],
                    [["bread", "milk"], ["butter", "cheese"]],
                ],
            }
        )

        miner = TestMiner(min_support=2)
        result = miner._prepare_dataset(df)
        print(result)

        # verify simultaneous purchases are grouped
        assert result[0][0] == ("bread", "milk")
        assert result[0][1] == ("eggs",)
        assert result[0][2] == ("butter", "cheese", "yogurt")
        assert result[1][0] == ("bread",)
        assert result[1][1] == ("milk", "eggs")
        assert result[2][0] == ("bread", "milk")
        assert result[2][1] == ("butter", "cheese")
