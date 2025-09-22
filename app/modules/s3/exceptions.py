"""
Exceções customizadas para o módulo S3
"""


class S3Exception(Exception):
    """Exceção base para erros relacionados ao S3"""
    pass


class S3FileNotFoundError(S3Exception):
    """Exceção para quando um arquivo não é encontrado no S3"""
    
    def __init__(self, s3_key: str):
        self.s3_key = s3_key
        super().__init__(f"Arquivo não encontrado no S3: {s3_key}")


class S3UploadError(S3Exception):
    """Exceção para erros durante upload para S3"""
    
    def __init__(self, s3_key: str, original_error: str = None):
        self.s3_key = s3_key
        self.original_error = original_error
        message = f"Erro ao fazer upload para S3: {s3_key}"
        if original_error:
            message += f" - {original_error}"
        super().__init__(message)


class S3DownloadError(S3Exception):
    """Exceção para erros durante download do S3"""
    
    def __init__(self, s3_key: str, original_error: str = None):
        self.s3_key = s3_key
        self.original_error = original_error
        message = f"Erro ao fazer download do S3: {s3_key}"
        if original_error:
            message += f" - {original_error}"
        super().__init__(message)


class S3DeleteError(S3Exception):
    """Exceção para erros durante deleção no S3"""
    
    def __init__(self, s3_key: str, original_error: str = None):
        self.s3_key = s3_key
        self.original_error = original_error
        message = f"Erro ao deletar arquivo do S3: {s3_key}"
        if original_error:
            message += f" - {original_error}"
        super().__init__(message)


class S3ConfigurationError(S3Exception):
    """Exceção para erros de configuração do S3"""
    
    def __init__(self, message: str):
        super().__init__(f"Erro de configuração S3: {message}")


class S3PathValidationError(S3Exception):
    """Exceção para erros de validação de caminhos S3"""
    
    def __init__(self, path: str, message: str = None):
        self.path = path
        if message:
            super().__init__(f"Caminho S3 inválido '{path}': {message}")
        else:
            super().__init__(f"Caminho S3 inválido: {path}")
