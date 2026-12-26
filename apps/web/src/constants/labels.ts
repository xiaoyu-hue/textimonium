export const ROUTE_LABELS: Record<string, string> = {
  concept: '概念相关原文',
  fragment: '字面命中原文',
  support: '支持',
  oppose: '冲突',
  stance: '观点原文',
  router: '坐标路由',
};

export const EXPRESSION_LABELS: Record<string, string> = {
  original: '原本',
  critical: '校勘本',
  translation: '译本',
  commentary: '注疏',
};

export const LICENSE_LABELS: Record<string, string> = {
  public_domain: '公版',
  open_license: '开放许可',
  restricted: '仅坐标与短摘录',
  owned_unverified: '未核验授权',
};

export const EMPTY_MESSAGE = '库中无原文可引';
export const DEGRADED_MESSAGE = '短词查询使用全库扫描，速度较慢';
export const EXAMPLES = ['仁是什么', '学而时习之', '人性可改变吗'];
