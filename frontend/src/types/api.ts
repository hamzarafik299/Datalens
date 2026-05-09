export type TrendPoint = {
  label: string;
  value: number;
  growth_rate?: number;
  metadata?: Record<string, unknown>;
};

export type ProductSummary = {
  id: number;
  source_primary: string;
  image_url?: string | null;
  product_url?: string | null;
  product_name_clean: string;
  category_normalized: string;
  price_mad: number;
  winning_score: number;
  score_popularity: number;
  score_social: number;
  score_trend: number;
  score_price: number;
  score_unicity: number;
  trend_7d: number;
  trend_30d: number;
  trend_90d: number;
  tags: Record<string, string[]>;
  computed_at: string;
};

export type ProductDetail = ProductSummary & {
  source_product_ids: number[];
  source_urls: Record<string, string>;
  rating_avg: number;
  reviews_count: number;
  orders_count: number;
  likes: number;
  comments: number;
  shares: number;
  tiktok_views: number;
  affordability_index: number;
  competition_index: number;
  originality_index: number;
  score_explanation: Record<string, unknown>;
  last_seen_at: string;
};

export type ProductListResponse = {
  meta: {
    total: number;
    limit: number;
    offset: number;
  };
  items: ProductSummary[];
};

export type DashboardStatsResponse = {
  total_products: number;
  average_score: number;
  winning_products: number;
  rising_categories: Array<Record<string, unknown>>;
  score_distribution: TrendPoint[];
  top_products: Array<Record<string, unknown>>;
  trend_alerts: Array<Record<string, unknown>>;
  updated_at: string;
};

export type CategoryAnalyticsResponse = {
  categories: Array<Record<string, unknown>>;
  heatmap: Array<Record<string, unknown>>;
  updated_at: string;
};

export type TrendAnalyticsResponse = {
  categories: Array<Record<string, unknown>>;
  colors: Array<Record<string, unknown>>;
  materials: Array<Record<string, unknown>>;
  price_ranges: Array<Record<string, unknown>>;
  seasonality: Array<Record<string, unknown>>;
  updated_at: string;
};

export type LoginResponse = {
  access_token: string;
  token_type: string;
};

