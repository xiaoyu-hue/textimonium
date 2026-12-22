import { useQuery } from '@tanstack/react-query';
import { postQuery } from '../api/client';

export function useEvidenceQuery(submitted: string) {
  return useQuery({
    queryKey: ['query', submitted],
    queryFn: () => postQuery(submitted),
    enabled: submitted.trim().length > 0,
    retry: false,
    staleTime: 60_000,
  });
}
