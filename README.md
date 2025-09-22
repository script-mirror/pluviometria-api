# API Pluviometria

# Dependency Injection System

Este sistema de injeção de dependências foi criado para simplificar e padronizar a criação de serviços e repositórios na aplicação.

## Estrutura

### 1. `app/core/service_dependencies.py`

Contém funções utilitárias para criar dependencies de forma padronizada:

- `create_service_dependency()`: Para serviços simples que precisam apenas de um repositório
- `create_service_dependency_with_custom_init()`: Para serviços com lógica de inicialização customizada
- `create_service_dependency_with_external_deps()`: Para serviços que precisam de dependências externas (como S3Service)

### 2. `app/modules/{module_name}/dependencies.py`

Cada módulo deve ter seu próprio arquivo de dependencies contendo:

- Função de dependency para o serviço principal
- Função de dependency para o repositório (se necessário)
- Dependencies adicionais específicas do módulo

## Como Usar

### 1. No Controller

```python
from fastapi import Depends
from app.modules.your_module.service import YourService
from app.modules.your_module.dependencies import get_your_service

@router.get("/")
async def find_all(self, service: YourService = Depends(get_your_service)):
    return await service.find_all()
```

### 2. Criando Dependencies Simples

```python
# dependencies.py
from app.core.service_dependencies import create_service_dependency
from app.modules.your_module.service import YourService
from app.modules.your_module.repository import YourRepository

get_your_service = create_service_dependency(YourService, YourRepository)
```

### 3. Criando Dependencies com Dependências Externas

```python
# dependencies.py
from app.core.service_dependencies import create_service_dependency_with_external_deps

def create_external_deps():
    # Configure external dependencies here
    s3_service = S3Service(...)
    return {"s3_service": s3_service}

get_your_service = create_service_dependency_with_external_deps(
    YourService, 
    YourRepository, 
    create_external_deps
)
```

### 4. Dependencies Customizadas

```python
# dependencies.py
from app.core.service_dependencies import create_service_dependency_with_custom_init

def service_factory(db: AsyncSession) -> YourService:
    repository = YourRepository(db)
    # Custom initialization logic
    special_config = load_special_config()
    return YourService(repository, special_config)

get_your_service = create_service_dependency_with_custom_init(service_factory)
```

## Vantagens

1. **Padronização**: Todas as dependencies seguem o mesmo padrão
2. **Reutilização**: Funções utilitárias reduzem código duplicado
3. **Testabilidade**: Dependencies podem ser facilmente mockadas
4. **Separação de Responsabilidades**: Dependencies ficam isoladas em arquivos específicos
5. **Flexibilidade**: Suporte a diferentes tipos de inicialização

## Script de Geração

O script `new_module.sh` foi atualizado para gerar automaticamente:

- Arquivo `dependencies.py` com dependency padrão
- Controller que usa a dependency do arquivo específico
- Service limpo sem lógica de dependency

### Uso do Script

```bash
./new_module.sh my_new_module
```

Isso criará:
- `app/modules/my_new_module/dependencies.py` - com `get_my_new_module_service`
- `app/modules/my_new_module/controller.py` - usando a dependency
- Outros arquivos padrão do módulo

## Exemplo Completo

Veja o módulo `raw_rain_map` como exemplo de implementation completa com dependencies simples e com S3Service.
