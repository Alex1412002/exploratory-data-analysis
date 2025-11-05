import pandas as pd
from sklearn.preprocessing import LabelEncoder
import numpy as np

def import_csv_data(file_path: str, with_header=False) -> pd.DataFrame:
    """
    Import and preprocess a CSV file.
    
    Args:
        file_path (str): Path to the CSV file
        
    Returns:
        pd.DataFrame: Preprocessed dataframe with encoded categorical variables
    """
    try:
        # Read CSV file
        df = pd.read_csv(file_path, header=0 if with_header else None)
        
        # Convert numeric column names to strings if needed
        df.columns = df.columns.astype(str)
        
        # Clean column names
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        df.columns = df.columns.str.replace(r'[^\w\s]', '', regex=True)
        
        # Handle missing values
        df = df.replace(['?', 'unknown', 'Unknown', 'NA', 'na', 'N/A', 'n/a'], np.nan)
        
        # Identify numeric and categorical columns
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        # Handle missing values in numeric columns
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df[col].fillna(df[col].mean(), inplace=True)
        
        # Encode categorical variables
        label_encoders = {}
        for col in categorical_cols:
            # Fill missing values with mode
            df[col].fillna(df[col].mode()[0], inplace=True)
            
            # Create and fit label encoder
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            label_encoders[col] = le
            
        return df
        
    except Exception as e:
        raise Exception(f"Error importing CSV file: {str(e)}")
    
    

    
    
# Test
if __name__ == "__main__":
    try:
        # Test avec le fichier sample_data.csv
        df = import_csv_data("sample_data.csv", with_header=True)
        print("Data imported and preprocessed successfully.")
        print("\nShape of the data:", df.shape)
        print("\nFirst few rows:")
        print(df.head())
        print("\nColumn types:")
        print(df.dtypes)
    except Exception as e:
        print(str(e))
