from minio import Minio
from io import BytesIO
from minio.error import S3Error
import os
from dotenv import load_dotenv

load_dotenv()


class MinioClient:
    """Client pour interagir avec MinIO S3"""



    def __init__(
        self,
        endpoint: str = None,
        access_key: str = None,
        secret_key: str = None,
        secure: bool = False,
    ):
        self.endpoint = endpoint or os.getenv("S3_ENDPOINT", "minio:9000")
        self.access_key = access_key or os.getenv("S3_ACCESS_KEY", "minioadmin")
        self.secret_key = secret_key or os.getenv("S3_SECRET_KEY", "supersecretpassword")
        self.secure = secure

        print(self.endpoint)
        print(self.access_key)
        print(self.secret_key)
        print(self.secure)

        # Minio client expects endpoint without protocol
        if self.endpoint.startswith("http://"):
            self.endpoint = self.endpoint.replace("http://", "")
        elif self.endpoint.startswith("https://"):
            self.endpoint = self.endpoint.replace("https://", "")

        self.client = Minio(
            self.endpoint,
            access_key=self.access_key,
            secret_key=self.secret_key,
            secure=self.secure,
        )

    def get_file(self, bucket_name: str, object_path: str) -> BytesIO:
        """
        Récupère un fichier depuis MinIO et le retourne en tant que BytesIO
        """
        try:
            response = self.client.get_object(bucket_name, object_path)
            data = BytesIO(response.read())
            response.close()
            response.release_conn()
            data.seek(0)
            return data
        except Exception as e:
            raise Exception(f"Erreur lors de la récupération du fichier: {str(e)}")

    def file_exists(self, bucket_name: str, object_path: str) -> bool:
        """Vérifie si un fichier existe dans le bucket"""
        try:
            self.client.stat_object(bucket_name, object_path)
            return True
        except Exception:
            return False

    def list_files(self, bucket_name: str, prefix: str = "") -> list[str]:
        """Liste les fichiers dans un bucket avec un préfixe optionnel"""
        try:
            objects = self.client.list_objects(bucket_name, prefix=prefix)
            return [obj.object_name for obj in objects]
        except Exception as e:
            raise Exception(f"Erreur lors du listage des fichiers: {str(e)}")

    def put_file(self, bucket_name: str, object_path: str, data: BytesIO, length: int):
        """
        Upload un fichier vers MinIO
        """
        try:
            data.seek(0)
            self.client.put_object(
                bucket_name,
                object_path,
                data,
                length,
                content_type="application/octet-stream",
            )
        except Exception as e:
            raise Exception(f"Erreur lors de l'upload du fichier: {str(e)}")

    def test_connection(self):
        try:
            self.client.list_buckets()
            print("Connexion à MinIO réussie !")
        except S3Error as e:
            print("Erreur MinIO :", e)
        except Exception as e:
            print("Impossible de se connecter :", e)
