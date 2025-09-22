class RawRainMapException(Exception):
    """Exceção base para erros relacionados a RawRainMap"""
    pass


class RawRainMapNotFoundError(RawRainMapException):
    """Exceção para quando um RawRainMap não é encontrado"""
    
    def __init__(self, entity_id: str):
        self.entity_id = entity_id
        super().__init__(f"RawRainMap com ID '{entity_id}' não foi encontrado")


class RawRainMapValidationError(RawRainMapException):
    """Exceção para erros de validação de RawRainMap"""
    
    def __init__(self, message: str, field: str = None):
        self.field = field
        if field:
            super().__init__(f"Erro de validação no campo '{field}': {message}")
        else:
            super().__init__(f"Erro de validação: {message}")


class RawRainMapS3Error(RawRainMapException):
    """Exceção para erros relacionados ao S3 no contexto de RawRainMap"""
    
    def __init__(self, message: str, s3_key: str = None):
        self.s3_key = s3_key
        if s3_key:
            super().__init__(f"Erro S3 para chave '{s3_key}': {message}")
        else:
            super().__init__(f"Erro S3: {message}")


class RawRainMapFileProcessingError(RawRainMapException):
    """Exceção para erros durante o processamento de arquivos"""
    
    def __init__(self, message: str, filename: str = None):
        self.filename = filename
        if filename:
            super().__init__(f"Erro processando arquivo '{filename}': {message}")
        else:
            super().__init__(f"Erro processando arquivo: {message}")
