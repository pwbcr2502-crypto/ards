/**
 * Cron Parser Utility
 * Provides cron expression generation, natural language parsing, validation, and human-readable descriptions
 */

export interface CronTemplate {
  id: string;
  label_zh: string;
  label_en: string;
  cron: string;
  category: 'daily' | 'weekly' | 'monthly' | 'hourly';
}

export const CRON_TEMPLATES: CronTemplate[] = [
  // Daily templates
  { id: 'daily_8am', label_zh: '每天早上8点', label_en: 'Daily at 8 AM', cron: '0 8 * * *', category: 'daily' },
  { id: 'daily_9am', label_zh: '每天早上9点', label_en: 'Daily at 9 AM', cron: '0 9 * * *', category: 'daily' },
  { id: 'daily_6pm', label_zh: '每天下午6点', label_en: 'Daily at 6 PM', cron: '0 18 * * *', category: 'daily' },
  { id: 'daily_twice', label_zh: '每天早晚各一次', label_en: 'Daily 8 AM & 6 PM', cron: '0 8,18 * * *', category: 'daily' },

  // Weekly templates
  { id: 'weekly_mon', label_zh: '每周一早上9点', label_en: 'Every Monday 9 AM', cron: '0 9 * * 1', category: 'weekly' },
  { id: 'weekly_fri', label_zh: '每周五下午5点', label_en: 'Every Friday 5 PM', cron: '0 17 * * 5', category: 'weekly' },
  { id: 'weekdays', label_zh: '工作日早上9点', label_en: 'Weekdays at 9 AM', cron: '0 9 * * 1-5', category: 'weekly' },
  { id: 'weekend', label_zh: '周末早上10点', label_en: 'Weekends at 10 AM', cron: '0 10 * * 0,6', category: 'weekly' },

  // Monthly templates
  { id: 'monthly_1st', label_zh: '每月1日早上9点', label_en: '1st of month 9 AM', cron: '0 9 1 * *', category: 'monthly' },
  { id: 'monthly_15th', label_zh: '每月15日早上9点', label_en: '15th of month 9 AM', cron: '0 9 15 * *', category: 'monthly' },
  { id: 'monthly_twice', label_zh: '每月1日和15日9点', label_en: '1st & 15th at 9 AM', cron: '0 9 1,15 * *', category: 'monthly' },

  // Hourly template
  { id: 'hourly', label_zh: '每小时整点', label_en: 'Every hour', cron: '0 * * * *', category: 'hourly' },
];

/**
 * Generate cron expression from schedule configuration
 * @param type - Schedule type: 'daily' | 'weekly' | 'monthly'
 * @param times - Array of time strings in 'HH:mm' format
 * @param daysOfWeek - Array of day numbers (0-6) for weekly schedules
 * @param daysOfMonth - Array of day numbers (1-31) for monthly schedules
 * @returns Cron expression string
 */
export function generateCronExpression(
  type: 'daily' | 'weekly' | 'monthly',
  times: string[],
  daysOfWeek?: number[],
  daysOfMonth?: number[]
): string {
  if (!times || times.length === 0) {
    throw new Error('At least one time is required');
  }

  // Parse times and extract unique hours and minutes
  const timeObjects = times.map(time => {
    const [hour, minute] = time.split(':').map(Number);
    return { hour, minute };
  });

  // Group by hour to handle multiple times
  const minutesByHour = new Map<number, number[]>();
  timeObjects.forEach(({ hour, minute }) => {
    if (!minutesByHour.has(hour)) {
      minutesByHour.set(hour, []);
    }
    minutesByHour.get(hour)!.push(minute);
  });

  // For simplicity, if all times share the same minute, use that minute with multiple hours
  const allMinutes = timeObjects.map(t => t.minute);
  const uniqueMinutes = [...new Set(allMinutes)];
  const allHours = timeObjects.map(t => t.hour);
  const uniqueHours = [...new Set(allHours)];

  let minute: string;
  let hour: string;

  if (uniqueMinutes.length === 1) {
    // All times have same minute
    minute = uniqueMinutes[0].toString();
    hour = uniqueHours.sort((a, b) => a - b).join(',');
  } else {
    // Multiple different times - use first time as reference
    // For complex scenarios, might need multiple cron expressions
    minute = timeObjects[0].minute.toString();
    hour = timeObjects[0].hour.toString();
  }

  switch (type) {
    case 'daily':
      return `${minute} ${hour} * * *`;

    case 'weekly':
      if (!daysOfWeek || daysOfWeek.length === 0) {
        throw new Error('Days of week are required for weekly schedule');
      }
      const days = daysOfWeek.sort((a, b) => a - b).join(',');
      return `${minute} ${hour} * * ${days}`;

    case 'monthly':
      if (!daysOfMonth || daysOfMonth.length === 0) {
        throw new Error('Days of month are required for monthly schedule');
      }
      const dates = daysOfMonth.sort((a, b) => a - b).join(',');
      return `${minute} ${hour} ${dates} * *`;

    default:
      throw new Error(`Unsupported schedule type: ${type}`);
  }
}

/**
 * Parse natural language input to schedule configuration
 * @param input - Natural language string
 * @param lang - Language ('zh' or 'en')
 * @returns Schedule configuration or null if parsing fails
 */
export function parseNaturalLanguage(
  input: string,
  lang: 'zh' | 'en' = 'zh'
): { type: 'daily' | 'weekly' | 'monthly'; times: string[]; daysOfWeek?: number[]; daysOfMonth?: number[] } | null {
  const trimmed = input.trim().toLowerCase();

  if (lang === 'zh') {
    // 每天(早上|上午)?(\d+)点(\d+分)?
    const dailyMatch = trimmed.match(/每天(?:早上|上午)?(\d+)点(?:(\d+)分)?/);
    if (dailyMatch) {
      const hour = parseInt(dailyMatch[1]);
      const minute = dailyMatch[2] ? parseInt(dailyMatch[2]) : 0;
      return { type: 'daily', times: [`${hour.toString().padStart(2, '0')}:${minute.toString().padStart(2, '0')}`] };
    }

    // 每天(下午|晚上)(\d+)点
    const dailyPmMatch = trimmed.match(/每天(?:下午|晚上)(\d+)点/);
    if (dailyPmMatch) {
      let hour = parseInt(dailyPmMatch[1]);
      if (hour < 12) hour += 12;
      return { type: 'daily', times: [`${hour.toString().padStart(2, '0')}:00`] };
    }

    // 每天早上8点和晚上8点
    const dailyMultipleMatch = trimmed.match(/每天.*?(\d+)点.*?(\d+)点/);
    if (dailyMultipleMatch && trimmed.includes('和')) {
      const times: string[] = [];
      const matches = trimmed.matchAll(/(\d+)点/g);
      for (const match of matches) {
        const hour = parseInt(match[1]);
        times.push(`${hour.toString().padStart(2, '0')}:00`);
      }
      if (times.length > 0) {
        return { type: 'daily', times };
      }
    }

    // 每(周|星期)(一|二|三|四|五|六|日)(\d+)点
    const weeklyMatch = trimmed.match(/每(?:周|星期)([一二三四五六日])(?:早上|上午)?(\d+)点/);
    if (weeklyMatch) {
      const dayMap: Record<string, number> = { '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '日': 0 };
      const dayOfWeek = dayMap[weeklyMatch[1]];
      const hour = parseInt(weeklyMatch[2]);
      return { type: 'weekly', times: [`${hour.toString().padStart(2, '0')}:00`], daysOfWeek: [dayOfWeek] };
    }

    // 工作日(\d+)点
    const weekdaysMatch = trimmed.match(/工作日(?:早上|上午)?(\d+)点/);
    if (weekdaysMatch) {
      const hour = parseInt(weekdaysMatch[1]);
      return { type: 'weekly', times: [`${hour.toString().padStart(2, '0')}:00`], daysOfWeek: [1, 2, 3, 4, 5] };
    }

    // 周末(\d+)点
    const weekendMatch = trimmed.match(/周末(?:早上|上午)?(\d+)点/);
    if (weekendMatch) {
      const hour = parseInt(weekendMatch[1]);
      return { type: 'weekly', times: [`${hour.toString().padStart(2, '0')}:00`], daysOfWeek: [0, 6] };
    }

    // 每月(\d+)(日|号)(\d+)点
    const monthlyMatch = trimmed.match(/每月(\d+)(?:日|号)(?:早上|上午)?(\d+)点/);
    if (monthlyMatch) {
      const dayOfMonth = parseInt(monthlyMatch[1]);
      const hour = parseInt(monthlyMatch[2]);
      return { type: 'monthly', times: [`${hour.toString().padStart(2, '0')}:00`], daysOfMonth: [dayOfMonth] };
    }

  } else if (lang === 'en') {
    // every day at (\d+)(:\d+)? (am|pm)?
    const dailyMatch = trimmed.match(/every\s+day\s+at\s+(\d+)(?::(\d+))?\s*(am|pm)?/);
    if (dailyMatch) {
      let hour = parseInt(dailyMatch[1]);
      const minute = dailyMatch[2] ? parseInt(dailyMatch[2]) : 0;
      if (dailyMatch[3] === 'pm' && hour < 12) hour += 12;
      if (dailyMatch[3] === 'am' && hour === 12) hour = 0;
      return { type: 'daily', times: [`${hour.toString().padStart(2, '0')}:${minute.toString().padStart(2, '0')}`] };
    }

    // daily at (\d+)
    const dailySimpleMatch = trimmed.match(/daily\s+at\s+(\d+)/);
    if (dailySimpleMatch) {
      const hour = parseInt(dailySimpleMatch[1]);
      return { type: 'daily', times: [`${hour.toString().padStart(2, '0')}:00`] };
    }

    // every (monday|tuesday|...) at (\d+)
    const weeklyMatch = trimmed.match(/every\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\s+at\s+(\d+)/);
    if (weeklyMatch) {
      const dayMap: Record<string, number> = {
        'sunday': 0, 'monday': 1, 'tuesday': 2, 'wednesday': 3,
        'thursday': 4, 'friday': 5, 'saturday': 6
      };
      const dayOfWeek = dayMap[weeklyMatch[1]];
      const hour = parseInt(weeklyMatch[2]);
      return { type: 'weekly', times: [`${hour.toString().padStart(2, '0')}:00`], daysOfWeek: [dayOfWeek] };
    }

    // weekdays at (\d+)
    const weekdaysMatch = trimmed.match(/weekdays?\s+at\s+(\d+)/);
    if (weekdaysMatch) {
      const hour = parseInt(weekdaysMatch[1]);
      return { type: 'weekly', times: [`${hour.toString().padStart(2, '0')}:00`], daysOfWeek: [1, 2, 3, 4, 5] };
    }

    // every (\d+)(st|nd|rd|th) at (\d+)
    const monthlyMatch = trimmed.match(/every\s+(\d+)(?:st|nd|rd|th)\s+at\s+(\d+)/);
    if (monthlyMatch) {
      const dayOfMonth = parseInt(monthlyMatch[1]);
      const hour = parseInt(monthlyMatch[2]);
      return { type: 'monthly', times: [`${hour.toString().padStart(2, '0')}:00`], daysOfMonth: [dayOfMonth] };
    }
  }

  return null;
}

/**
 * Convert cron expression to human-readable description
 * @param cron - Cron expression string
 * @param lang - Language ('zh' or 'en')
 * @returns Human-readable description
 */
export function getCronDescription(cron: string, lang: 'zh' | 'en' = 'zh'): string {
  const parts = cron.trim().split(/\s+/);
  if (parts.length < 5) {
    return lang === 'zh' ? '无效的Cron表达式' : 'Invalid cron expression';
  }

  const [minute, hour, dayOfMonth, _month, dayOfWeek] = parts;

  // Check for templates first
  const template = CRON_TEMPLATES.find(t => t.cron === cron);
  if (template) {
    return lang === 'zh' ? template.label_zh : template.label_en;
  }

  // Parse components
  const parseComponent = (comp: string): number[] | string => {
    if (comp === '*') return '*';
    if (comp.includes(',')) return comp.split(',').map(Number);
    if (comp.includes('-')) {
      const [start, end] = comp.split('-').map(Number);
      return Array.from({ length: end - start + 1 }, (_, i) => start + i);
    }
    return [Number(comp)];
  };

  const minuteParsed = parseComponent(minute);
  const hourParsed = parseComponent(hour);
  const dayOfMonthParsed = parseComponent(dayOfMonth);
  const dayOfWeekParsed = parseComponent(dayOfWeek);

  // Format time
  const formatTime = (h: number, m: number): string => {
    return `${h.toString().padStart(2, '0')}:${m.toString().padStart(2, '0')}`;
  };

  // Generate description
  let desc = '';

  if (lang === 'zh') {
    // Day of week
    if (dayOfWeekParsed !== '*') {
      const dayNames = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
      const days = Array.isArray(dayOfWeekParsed) ? dayOfWeekParsed.map(d => dayNames[d]).join('、') : dayNames[Number(dayOfWeekParsed)];
      desc += `每${days}`;
    } else if (dayOfMonthParsed !== '*') {
      const days = Array.isArray(dayOfMonthParsed) ? dayOfMonthParsed.join('、') : dayOfMonthParsed;
      desc += `每月${days}日`;
    } else {
      desc += '每天';
    }

    // Time
    if (hourParsed === '*') {
      desc += '每小时';
      if (minuteParsed !== '*') {
        const mins = Array.isArray(minuteParsed) ? minuteParsed[0] : Number(minuteParsed);
        desc += `${mins}分`;
      } else {
        desc += '整点';
      }
    } else {
      const hours = Array.isArray(hourParsed) ? hourParsed : [Number(hourParsed)];
      const mins = Array.isArray(minuteParsed) ? minuteParsed[0] : (minuteParsed === '*' ? 0 : Number(minuteParsed));
      const times = hours.map(h => formatTime(h, Number(mins))).join('和');
      desc += `的${times}`;
    }
  } else {
    // English
    if (dayOfWeekParsed !== '*') {
      const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
      const days = Array.isArray(dayOfWeekParsed) ? dayOfWeekParsed.map(d => dayNames[d]).join(', ') : dayNames[Number(dayOfWeekParsed)];
      desc += `Every ${days}`;
    } else if (dayOfMonthParsed !== '*') {
      const days = Array.isArray(dayOfMonthParsed) ? dayOfMonthParsed.join(', ') : dayOfMonthParsed;
      desc += `Every month on day ${days}`;
    } else {
      desc += 'Daily';
    }

    // Time
    if (hourParsed === '*') {
      desc += ' every hour';
      if (minuteParsed !== '*') {
        const mins = Array.isArray(minuteParsed) ? minuteParsed[0] : Number(minuteParsed);
        desc += ` at minute ${mins}`;
      }
    } else {
      const hours = Array.isArray(hourParsed) ? hourParsed : [Number(hourParsed)];
      const mins = Array.isArray(minuteParsed) ? minuteParsed[0] : (minuteParsed === '*' ? 0 : Number(minuteParsed));
      const times = hours.map(h => formatTime(h, Number(mins))).join(' and ');
      desc += ` at ${times}`;
    }
  }

  return desc;
}

/**
 * Validate cron expression basic syntax
 * @param cron - Cron expression string
 * @returns True if valid, false otherwise
 */
export function validateCronExpression(cron: string): boolean {
  const parts = cron.trim().split(/\s+/);
  if (parts.length !== 5) {
    return false;
  }

  const [minute, hour, dayOfMonth, month, dayOfWeek] = parts;

  // Validate minute (0-59)
  if (!isValidCronComponent(minute, 0, 59)) return false;

  // Validate hour (0-23)
  if (!isValidCronComponent(hour, 0, 23)) return false;

  // Validate day of month (1-31)
  if (!isValidCronComponent(dayOfMonth, 1, 31)) return false;

  // Validate month (1-12)
  if (!isValidCronComponent(month, 1, 12)) return false;

  // Validate day of week (0-6)
  if (!isValidCronComponent(dayOfWeek, 0, 6)) return false;

  return true;
}

/**
 * Validate a single cron component
 */
function isValidCronComponent(comp: string, min: number, max: number): boolean {
  if (comp === '*') return true;

  // Handle comma-separated values
  if (comp.includes(',')) {
    const values = comp.split(',');
    return values.every(v => isValidCronComponent(v, min, max));
  }

  // Handle ranges
  if (comp.includes('-')) {
    const [start, end] = comp.split('-').map(Number);
    return !isNaN(start) && !isNaN(end) && start >= min && end <= max && start <= end;
  }

  // Handle step values
  if (comp.includes('/')) {
    const [range, step] = comp.split('/');
    const stepNum = Number(step);
    if (isNaN(stepNum) || stepNum <= 0) return false;
    if (range === '*') return true;
    return isValidCronComponent(range, min, max);
  }

  // Handle single number
  const num = Number(comp);
  return !isNaN(num) && num >= min && num <= max;
}

/**
 * Calculate next run times for a cron expression
 * @param cron - Cron expression string
 * @param count - Number of next run times to calculate (default: 5)
 * @returns Array of ISO date strings
 */
export function getNextRunTimes(cron: string, count: number = 5): string[] {
  if (!validateCronExpression(cron)) {
    return [];
  }

  const parts = cron.trim().split(/\s+/);
  const [minuteStr, hourStr, dayOfMonthStr, monthStr, dayOfWeekStr] = parts;

  const parseValues = (str: string, min: number, max: number): number[] => {
    if (str === '*') return Array.from({ length: max - min + 1 }, (_, i) => min + i);
    if (str.includes(',')) return str.split(',').map(Number);
    if (str.includes('-')) {
      const [start, end] = str.split('-').map(Number);
      return Array.from({ length: end - start + 1 }, (_, i) => start + i);
    }
    return [Number(str)];
  };

  const minutes = parseValues(minuteStr, 0, 59);
  const hours = parseValues(hourStr, 0, 23);
  const daysOfMonth = dayOfMonthStr === '*' ? null : parseValues(dayOfMonthStr, 1, 31);
  const daysOfWeek = dayOfWeekStr === '*' ? null : parseValues(dayOfWeekStr, 0, 6);

  const results: string[] = [];
  const now = new Date();
  let current = new Date(now);
  current.setSeconds(0);
  current.setMilliseconds(0);

  // Iterate through next 1000 minutes to find matching times
  let iterations = 0;
  const maxIterations = 60 * 24 * 100; // Search up to 100 days ahead

  while (results.length < count && iterations < maxIterations) {
    current.setMinutes(current.getMinutes() + 1);
    iterations++;

    const minute = current.getMinutes();
    const hour = current.getHours();
    const dayOfMonth = current.getDate();
    const dayOfWeek = current.getDay();

    // Check if current time matches cron expression
    if (!minutes.includes(minute)) continue;
    if (!hours.includes(hour)) continue;
    if (monthStr !== '*') {
      const month = current.getMonth() + 1;
      if (!parseValues(monthStr, 1, 12).includes(month)) continue;
    }

    // Check day constraints
    let dayMatch = false;
    if (daysOfMonth === null && daysOfWeek === null) {
      dayMatch = true; // Both are *, matches any day
    } else if (daysOfMonth !== null && daysOfWeek !== null) {
      // Both specified, match either (OR logic)
      dayMatch = daysOfMonth.includes(dayOfMonth) || daysOfWeek.includes(dayOfWeek);
    } else if (daysOfMonth !== null) {
      dayMatch = daysOfMonth.includes(dayOfMonth);
    } else if (daysOfWeek !== null) {
      dayMatch = daysOfWeek.includes(dayOfWeek);
    }

    if (dayMatch) {
      results.push(current.toISOString());
    }
  }

  return results;
}
