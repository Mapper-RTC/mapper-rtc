Obrigado pelo interesse em contribuir com o `mapper-rtc`. 🫂❤️

Criei o projeto com a intenção de unir meus conhecimentos em desenvolvimento de software e na área tributária, onde atuei como analista de suporte no interior de São Paulo. Antes de enviar uma alteração, leia o nosso *[código de conduta](CODE_OF_CONDUCT.md)*. 

### Uso Responsável

O Mapper RTC é para consultas pontuais, feitas por pessoas ou por sistemas que buscam um código de cada vez. Por favor, não use a API para *crawling*, varreduras em massa ou *loops* de requisições. Se precisar da base completa, baixe os JSONs em `data/processed/` ou rode a API localmente.

Este é um projeto independente e informativo, sem vínculo com órgãos públicos. Não há SLA nem garantia de que a API fique sempre no ar. Os dados podem ter inconsistências ou demorar a refletir mudanças na legislação, então confira sempre a documentação oficial da NFS-e.

Sugestões ou correções? Escreva para 📩 *[arthursipereira.contato@gmail.com](mailto:arthursipereira.contato@gmail.com).* 

### Como contribuir

Para bugs, abra uma issue com o comportamento esperado, o que aconteceu e como reproduzir. Se a ideia for uma funcionalidade nova ou uma mudança nas regras tributárias ou no processamento dos dados, abra a issue antes de programar, para alinharmos o escopo.

1. Crie uma branch a partir da `main`.

2. Faça as alterações, mantendo o código simples e legível.

3. Antes de abrir o Pull Request, confira se a API sobe sem erros e os endpoints respondem, nenhum arquivo sensível entrou no commit e se os JSONs em `data/processed/` foram gerados de novo com `python scripts/runner.py --force` (se você mexeu nas planilhas ou nos scripts).

4. Escreva os commits no padrão *[Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/)*:

   - 🧩 `feat:` nova funcionalidade;
   - 🐛 `fix:` correção de bug;
   - 📑 `docs:` documentação;
   - ♻️ `refactor:` refatoração sem mudança de comportamento;
   - ⚙️ `chore:` manutenção, configurações e dependências.

5. Abra o Pull Request explicando o que mudou e por quê.