import { useQuery } from '@tanstack/react-query';
import apiClient from '../api/client';
import type { Article } from '../types';

interface ArticlesResponse {
  items: Article[];
  page: number;
  total_items: number;
  total_pages: number;
  items_per_page: number;
}

async function fetchArticles(): Promise<Article[]> {
  // [수정] limit: 100 파라미터를 추가하여 최대 100개의 기사를 요청합니다.
  const { data } = await apiClient.get<{ data: ArticlesResponse }>('/articles', {
    params: { limit: 100 } 
  });

  // 백엔드 응답 구조({ data: { items: [...] } })에 맞춰 배열을 반환합니다.
  return data.data.items;
}

export function useArticles() {
  return useQuery({
    queryKey: ['articles'],
    queryFn: fetchArticles,
    staleTime: 1000 * 60 * 5, // 5분
  });
}
