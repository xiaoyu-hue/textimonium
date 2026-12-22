import { useQuery } from '@tanstack/react-query';
import { getContext } from '../api/client';

export function usePassageContext(urn: string | null) {
  return useQuery({
    queryKey: ['context', urn],
    queryFn: () => getContext(urn as string),
    enabled: urn !== null,
    retry: false,
    staleTime: 60_000,
  });
}
