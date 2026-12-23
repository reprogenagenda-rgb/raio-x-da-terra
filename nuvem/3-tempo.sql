-- Imóveis com desenho pesado passam dos 3 segundos padrão da API. Só estas duas funções do Raio-X ganham mais tempo.
alter function public.raiox_enviar(text, jsonb, text) set statement_timeout = '30s';
alter function public.raiox_baixar(text, bigint) set statement_timeout = '30s';
