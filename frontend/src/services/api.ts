import axios from "axios";
import {
  CategoryAnalyticsResponse,
  DashboardStatsResponse,
  LoginResponse,
  ProductDetail,
  ProductListResponse,
  TrendAnalyticsResponse,
} from "@/types/api";
import { getToken } from "@/services/session";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1",
  timeout: 10_000,
});

api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export async function login(email: string, password: string) {
  const { data } = await api.post<LoginResponse>("/auth/login", { email, password });
  return data;
}

export async function fetchDashboardStats() {
  const { data } = await api.get<DashboardStatsResponse>("/dashboard/stats");
  return data;
}

export async function fetchTopProducts(params: {
  limit?: number;
  offset?: number;
  min_score?: number;
  category?: string;
  source?: string;
}) {
  const { data } = await api.get<ProductListResponse>("/top-products", { params });
  return data;
}

export async function fetchTrendAnalytics() {
  const { data } = await api.get<TrendAnalyticsResponse>("/analytics/trends");
  return data;
}

export async function fetchCategoryAnalytics() {
  const { data } = await api.get<CategoryAnalyticsResponse>("/analytics/categories");
  return data;
}

export async function fetchProduct(productId: number) {
  const { data } = await api.get<ProductDetail>(`/products/${productId}`);
  return data;
}

export async function compareProducts(productIds: number[]) {
  const { data } = await api.post<{ items: ProductDetail[] }>("/products/compare", {
    product_ids: productIds,
  });
  return data;
}

