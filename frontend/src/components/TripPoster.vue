<script setup lang="ts">
import { computed, ref } from 'vue'
import { QRCode } from 'ant-design-vue'
import { useI18n } from 'vue-i18n'
import type { Attraction, TripPlan } from '@/types'
import { dayColor } from '@/services/posterMap'

const props = defineProps<{ plan: TripPlan, photo: (stop: Attraction) => string }>()
const { t, locale } = useI18n()
const sheet = ref<HTMLElement>()
const route = ref<HTMLImageElement>()
defineExpose({ sheet, route })
const copy = computed(() => {
  const days = props.plan.days.length
  if (locale.value.startsWith('ja')) return [days + '日間', '旅の記録', '旅のヒント', '事前予約が必要', 'ルート概略図']
  if (locale.value.startsWith('en')) return [days + (days === 1 ? ' day' : ' days'), 'Travel journal', 'Travel tips', 'Book ahead', 'Route sketch']
  return [days + ' 天', '旅行手记', '旅行建议', '需提前预约', '路线示意图']
})
const costs = computed(() => {
  const budget = props.plan.budget
  if (!budget) return []
  const rows = [
    { label: t('result.budget.attraction'), amount: budget.total_attractions },
    { label: t('result.budget.hotel'), amount: budget.total_hotels },
    { label: t('result.budget.meal'), amount: budget.total_meals },
    { label: t('result.budget.transport'), amount: budget.total_transportation }
  ]
  if (budget.total_inter_city_transport) rows.push({ label: t('result.interCityTransport'), amount: budget.total_inter_city_transport })
  return rows
})
const degrees = (temp: unknown) => temp == null ? '—' : String(temp).replace(/[°℃C]+$/i, '') + '°C'
</script>

<template>
  <Teleport to="body">
    <div aria-hidden="true" style="position:absolute;left:-10000px;top:0;pointer-events:none">
      <article ref="sheet" class="paper">
        <small>TRIPSTAR　 /　 TRAVEL JOURNAL</small>
        <h1>{{ plan.cities?.join(' → ') || plan.city }}<br><span>{{ copy[0] }}</span> {{ copy[1] }}</h1>
        <div class="dates">{{ plan.start_date }}　—　{{ plan.end_date }}</div>
        <section v-if="plan.overall_suggestions">
          <small>TRAVEL TIPS</small><h2>{{ copy[2] }}</h2>
          <p>{{ plan.overall_suggestions }}</p>
        </section>
        <section v-if="plan.budget">
          <small>BUDGET</small><h2>{{ t('result.budget.title') }}</h2>
          <div class="row costs">
            <div v-for="cost in costs" :key="cost.label">{{ cost.label }}<strong>¥{{ cost.amount ?? '—' }}</strong></div>
          </div>
          <div class="row total">{{ t('result.budget.total') }}<b>¥{{ plan.budget.total }}</b></div>
        </section>
        <section v-if="plan.weather_info?.length">
          <small>FORECAST</small><h2>{{ t('result.weatherTitle') }}</h2>
          <div class="row weather">
            <div v-for="(weather, index) in plan.weather_info" :key="index">
              {{ weather.city }} {{ weather.date }}
              <strong>{{ degrees(weather.day_temp) }} / {{ degrees(weather.night_temp) }}</strong>
              {{ weather.day_weather }} · {{ weather.night_weather }}
              <div>{{ weather.wind_direction }} {{ weather.wind_power }}</div>
            </div>
          </div>
        </section>
        <section v-if="plan.days.some(day => day.attractions.length)">
          <small>ROUTE</small><h2>{{ t('result.mapTitle') }}</h2>
          <img ref="route" class="route-map" alt="">
          <div v-for="(day,index) in plan.days" :key="index" class="legend">
            <b :style="{ borderColor: dayColor(index) }">{{ index + 1 }} · {{ day.city }}</b>
            {{ day.attractions.map(stop => stop.name).join(' → ') || day.transfer_info }}
          </div>
        </section>
        <section>
          <small>ITINERARY</small><h2>{{ t('result.dailyTitle') }}</h2>
          <div v-for="(day,index) in plan.days" :key="index" class="day">
            <h3><b :style="{ color: dayColor(index) }">{{ String(index+1).padStart(2,'0') }}</b>{{ day.date }}　{{ day.city }}</h3>
            <p>{{ day.description }}</p>
            <p v-if="day.transfer_info || day.transportation">{{ day.transfer_info || day.transportation }}</p>
            <div v-for="(stop,order) in day.attractions" :key="order" class="row stop">
              <img v-if="photo(stop)" crossorigin="anonymous" :src="photo(stop)" alt="">
              <div>
                <strong><span>{{ index+1 }}-{{ order+1 }}</span>　{{ stop.name }}</strong>
                <span v-if="stop.visit_duration">{{ t('result.export.durationLine', { duration: stop.visit_duration }) }}　</span>
                <span v-if="stop.ticket_price != null">¥{{ stop.ticket_price }}</span>
                <p>{{ stop.description }}</p>
                <aside v-if="stop.reservation_required || stop.reservation_tips">{{ copy[3] }}　{{ stop.reservation_tips }}</aside>
              </div>
            </div>
            <small v-if="day.meals?.length">{{ t('result.mealsTitle') }}</small>
            <div v-for="meal in day.meals" :key="meal.type" class="row meal">
              <div>{{ t('result.meals.' + meal.type) }}　{{ meal.name }}</div>
              <b v-if="meal.estimated_cost != null">¥{{ meal.estimated_cost }}</b>
            </div>
            <aside v-if="day.hotel?.name || day.accommodation" class="row hotel">
              <div><b>{{ day.hotel?.name || day.accommodation }}</b><br>{{ day.hotel?.address }}</div>
              <b v-if="day.hotel?.estimated_cost != null">¥{{ day.hotel.estimated_cost }}</b>
              <b v-else>{{ day.hotel?.price_range }}</b>
            </aside>
          </div>
        </section>
        <div class="row credit">
          <QRCode value="https://github.com/1sdv/TripStar" :size="106" :bordered="false" bg-color="#fff" />
          <div><small>TRIPSTAR</small><p>{{ t('result.export.footer') }}</p>github.com/1sdv/TripStar</div>
        </div>
      </article>
    </div>
  </Teleport>
</template>

<style scoped>
.paper {
  width:900px; box-sizing:border-box; padding:46px 52px; background:#f5f2ec;
  color:#1a1a1a; font:17px/1.65 'PingFang SC','Microsoft YaHei',sans-serif;
  overflow-wrap:anywhere; text-align:left;
}
.paper * { box-sizing:border-box; margin:0; }
.paper small, .paper span { color:#946f38; font-weight:700 }
.paper small { display:block; letter-spacing:3px; font-size:12px }
.paper h1 { font:800 62px/1.12 'PingFang SC','Microsoft YaHei',sans-serif; letter-spacing:-2px; margin:22px 0; color:#141414 }
.paper h1 span { color:#b08d57 }
.dates { border-top:2px solid #b08d57; padding-top:12px; letter-spacing:2px }
.paper section, .paper .credit { margin-top:46px }
.paper h2 { display:flex; align-items:center; font-size:26px; margin:4px 0 16px; color:#141414 }
.paper h2::after { content:''; flex:1; border-top:1px solid #d7cab6; margin-left:18px }
.paper p { white-space:pre-line; color:#514b42 }
.row { display:flex; align-items:center; justify-content:space-between }
.costs > div,.weather > div { flex:1; text-align:center; padding:14px 6px; font-size:15px }
.costs > div + div { border-left:1px solid #dfd4c2 }
.paper strong { display:block; font-size:22px; color:#141414 }
.paper .total { background:linear-gradient(105deg,#a88048,#d6b376); color:white; padding:12px 24px; margin-top:16px }
.total b { font-size:34px }
.weather { flex-wrap:wrap; align-items:stretch; margin:0 -5px }
.weather > div { flex-basis:180px; background:#fcfaf6; margin:5px }
.paper .route-map { width:100%; display:block; border:1px solid #e2dbce; padding:5px; background:#fcfaf6 }
.paper .legend { margin-top:10px; font-size:15px }
.legend b { border-left:6px solid; padding:0 12px }
.paper .day { margin-top:32px }
.paper h3 { display:flex; align-items:center; border-bottom:1px solid #d7cab6; font-size:21px; color:#141414 }
.paper h3 b { font-size:46px; margin-right:18px }
.paper .stop { align-items:flex-start; margin:24px 0 }
.stop img { width:202px; flex:none; margin-right:22px }
.stop div { flex:1 }
.paper aside { margin-top:12px; padding:9px 14px; background:#f7e8c9; font-size:15px }
.meal { padding:7px 0; border-bottom:1px dotted #cebea5 }
.paper .hotel { background:#fcfaf6; padding:18px }
.credit { justify-content:flex-start; border-top:1px solid #d7cab6; padding-top:24px; font-size:14px }
.credit > div + div { margin-left:20px }
</style>
