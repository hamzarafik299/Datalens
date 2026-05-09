import { useQuery } from "@tanstack/react-query";
import {
  compareProducts,
  fetchCategoryAnalytics,
  fetchDashboardStats,
  fetchTopProducts,
  fetchTrendAnalytics,
} from "@/services/api";

export function useDashboardStats() {
  return useQuery({
    queryKey: ["dashboard-stats"],
    queryFn: fetchDashboardStats,
  });
}

export function useTopProducts(filters: {
  limit: number;
  offset: number;
  min_score: number;
  category?: string;
  source?: string;
}) {
  return useQuery({
    queryKey: ["top-products", filters],
    queryFn: () => fetchTopProducts(filters),
  });
}

export function useTrendAnalytics() {
  return useQuery({
    queryKey: ["trend-analytics"],
    queryFn: fetchTrendAnalytics,
  });
}

export function useCategoryAnalytics() {
  return useQuery({
    queryKey: ["category-analytics"],
    queryFn: fetchCategoryAnalytics,
  });
}

export function useCompareProducts(productIds: number[]) {
  return useQuery({
    queryKey: ["compare-products", productIds],
    queryFn: () => compareProducts(productIds),
    enabled: productIds.length >= 2,
  });
}

