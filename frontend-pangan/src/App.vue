<script setup>
import { ref, onMounted } from 'vue'

const selectedCommodity = ref('Beras')
const predictedPrice = ref(null)
const isLoading = ref(false)
const commodities = ref([])
const errorMessage = ref(null)
const predictionInfo = ref(null)

const API_URL = 'http://localhost:5000/api'

// Load daftar komoditas dari backend
onMounted(async () => {
  try {
    const response = await fetch(`${API_URL}/commodities`)
    const data = await response.json()
    if (data.success) {
      commodities.value = data.commodities
      if (commodities.value.length > 0) {
        selectedCommodity.value = commodities.value[0]
      }
    }
  } catch (error) {
    console.error('Error loading commodities:', error)
    // Fallback ke data statis
    commodities.value = [
      'Beras',
      'Daging Ayam',
      'Daging Sapi',
      'Telur Ayam',
      'Bawang Merah',
      'Bawang Putih',
      'Cabai Merah',
      'Cabai Rawit',
      'Minyak Goreng',
      'Gula Pasir'
    ]
  }
})

const predictPrice = async () => {
  isLoading.value = true
  errorMessage.value = null
  predictedPrice.value = null
  predictionInfo.value = null

  try {
    const response = await fetch(`${API_URL}/predict`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        commodity: selectedCommodity.value
      })
    })

    const data = await response.json()

    if (data.success) {
      predictedPrice.value = data.predicted_price
      predictionInfo.value = {
        method: data.method,
        message: data.message,
        mae: data.mae,
        rmse: data.rmse,
        dataPoints: data.data_points
      }
    } else {
      errorMessage.value = data.error || 'Terjadi kesalahan'
    }
  } catch (error) {
    errorMessage.value = 'Tidak dapat terhubung ke server. Pastikan backend berjalan.'
    console.error('Error:', error)
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="min-h-screen bg-gradient-to-br from-emerald-50 via-teal-50 to-cyan-50">
    <!-- Prediction Card Only -->
    <section id="predict" class="py-20 px-4 sm:px-6 lg:px-8">
      <div class="max-w-4xl mx-auto">
        <div class="bg-white rounded-2xl shadow-2xl p-8 md:p-12">
          <h2 class="text-3xl md:text-4xl font-bold text-center text-gray-900 mb-8">
            Coba Prediksi Harga
          </h2>

          <div class="space-y-6">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                Pilih Komoditas
              </label>
              <select
                v-model="selectedCommodity"
                class="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-emerald-500 focus:ring-2 focus:ring-emerald-200 outline-none transition-all"
              >
                <option v-for="commodity in commodities" :key="commodity" :value="commodity">
                  {{ commodity }}
                </option>
              </select>
            </div>

            <button
              @click="predictPrice"
              :disabled="isLoading"
              class="w-full bg-emerald-600 text-white py-4 rounded-lg font-semibold hover:bg-emerald-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed shadow-lg hover:shadow-xl"
            >
              <span v-if="!isLoading">Prediksi Harga</span>
              <span v-else class="flex items-center justify-center">
                <svg class="animate-spin h-5 w-5 mr-3" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Memproses...
              </span>
            </button>

            <!-- Error Message -->
            <div
              v-if="errorMessage"
              class="mt-4 p-4 bg-red-50 border-2 border-red-200 rounded-lg text-red-700 animate-fade-in"
            >
              <p class="font-semibold">Error:</p>
              <p class="text-sm">{{ errorMessage }}</p>
            </div>

            <!-- Prediction Result -->
            <div
              v-if="predictedPrice"
              class="mt-8 p-6 bg-gradient-to-r from-emerald-50 to-teal-50 rounded-xl border-2 border-emerald-200 animate-fade-in"
            >
              <p class="text-sm text-gray-600 mb-2">Prediksi Harga Bulan Depan:</p>
              <p class="text-4xl font-bold text-emerald-600">
                Rp {{ predictedPrice.toLocaleString('id-ID') }}
              </p>
              <p class="text-sm text-gray-500 mt-2">untuk {{ selectedCommodity }}</p>

              <!-- Additional Info -->
              <div v-if="predictionInfo" class="mt-4 pt-4 border-t border-emerald-200">
                <p class="text-xs text-gray-500">
                  <span v-if="predictionInfo.message">{{ predictionInfo.message }}</span>
                  <span v-if="predictionInfo.dataPoints"> • Data: {{ predictionInfo.dataPoints }} bulan</span>
                  <span v-if="predictionInfo.mae"> • MAE: {{ predictionInfo.mae.toFixed(0) }}</span>
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
@keyframes fade-in {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in {
  animation: fade-in 0.5s ease-out;
}
</style>
