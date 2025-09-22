from typing import Optional
import logging


class S3PathBuilder:
    """
    Classe responsável por construir caminhos padronizados para objetos S3
    """
    
    def __init__(self, bucket_name: str, base_folder: str):
        """
        Inicializa o construtor de paths S3
        
        Args:
            bucket_name: Nome do bucket S3
            base_folder: Pasta base para os arquivos (ex: 'raw_rain_map')
        """
        self.bucket_name = bucket_name
        self.base_folder = base_folder.strip('/')  # Remove barras no início e fim
        self.logger = logging.getLogger(__name__)
        
    def build_file_path(self, entity_name:str, entity_id: str, filename: str) -> str:
        """
        Constrói o caminho completo para um arquivo específico
        
        Args:
            entity_id: ID da entidade (ex: UUID do RawRainMap)
            filename: Nome do arquivo
            
        Returns:
            Caminho completo no formato: base_folder/filename_prefix/entity_id_filename
        """
        
        path = f"{self.base_folder}/{entity_name}/{entity_id}_{filename}"
        self.logger.debug(f"Built file path: {path}")
        return path
        
    def build_folder_path(self, entity_id: str) -> str:
        """
        Constrói o caminho da pasta para uma entidade específica
        
        Args:
            entity_id: ID da entidade
            
        Returns:
            Caminho da pasta no formato: base_folder/entity_id/
        """
        path = f"{self.base_folder}/{entity_id}/"
        self.logger.debug(f"Built folder path: {path}")
        return path
        
    def extract_filename_from_path(self, s3_key: str) -> Optional[str]:
        """
        Extrai o nome do arquivo de um caminho S3 completo, removendo o ID da entidade
        
        Args:
            s3_key: Caminho completo do S3
            
        Returns:
            Nome do arquivo sem o ID da entidade ou None se não conseguir extrair
        """
        try:
            parts = s3_key.split('/')
            if len(parts) >= 3 and parts[0] == self.base_folder:
                full_filename = parts[2]
                if "_" in full_filename:
                    underscore_index = full_filename.find("_")
                    filename = full_filename[underscore_index + 1:]
                    self.logger.debug(f"Extracted filename: {filename} from s3_key: {s3_key}")
                    return filename
                return full_filename
            return None
        except Exception as e:
            self.logger.warning(f"Error extracting filename from s3_key {s3_key}: {str(e)}")
            return None
            
    def extract_entity_id_from_path(self, s3_key: str) -> Optional[str]:
        """
        Extrai o ID da entidade de um caminho S3 completo
        
        Args:
            s3_key: Caminho completo do S3
            
        Returns:
            ID da entidade ou None se não conseguir extrair
        """
        try:
            parts = s3_key.split('/')
            if len(parts) >= 3 and parts[0] == self.base_folder:
                full_filename = parts[2]  # entity_id_filename
                if "_" in full_filename:
                    entity_id = full_filename.split("_")[0]
                    self.logger.debug(f"Extracted entity_id: {entity_id} from s3_key: {s3_key}")
                    return entity_id
                return None 
            return None
        except Exception as e:
            self.logger.warning(f"Error extracting entity_id from s3_key {s3_key}: {str(e)}")
            return None
            
    def validate_path(self, s3_key: str) -> bool:
        """
        Valida se um caminho S3 segue o padrão esperado
        
        Args:
            s3_key: Caminho para validar
            
        Returns:
            True se o caminho é válido, False caso contrário
        """
        try:
            parts = s3_key.split('/')
            is_valid = (
                len(parts) >= 3 and 
                parts[0] == self.base_folder and
                parts[1] != '' and  # filename_prefix não pode estar vazio
                parts[2] != '' and  # entity_id_filename não pode estar vazio
                "_" in parts[2]     # deve ter o formato entity_id_filename
            )
            self.logger.debug(f"Path validation for {s3_key}: {is_valid}")
            return is_valid
        except Exception as e:
            self.logger.warning(f"Error validating path {s3_key}: {str(e)}")
            return False
