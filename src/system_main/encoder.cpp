#include "encoder.h"

bool IRAM_ATTR DriveEncoder::onReach(pcnt_unit_handle_t,
                                     const pcnt_watch_event_data_t* eventData,
                                     void* context) {
  auto* self = static_cast<DriveEncoder*>(context);
  portENTER_CRITICAL_ISR(&self->mux_);
  self->accumulated_ += eventData->watch_point_value;
  portEXIT_CRITICAL_ISR(&self->mux_);
  return false;
}

bool DriveEncoder::begin(int pinA, int pinB, bool invert) {
  pcnt_unit_config_t unitConfig = {};
  unitConfig.low_limit = -PCNT_LIMIT;
  unitConfig.high_limit = PCNT_LIMIT;
  if (pcnt_new_unit(&unitConfig, &unit_) != ESP_OK) return false;

  pcnt_glitch_filter_config_t filterConfig = {};
  filterConfig.max_glitch_ns = 1000;
  if (pcnt_unit_set_glitch_filter(unit_, &filterConfig) != ESP_OK) return false;

  pcnt_channel_handle_t channelA = nullptr;
  pcnt_channel_handle_t channelB = nullptr;
  pcnt_chan_config_t configA = {};
  configA.edge_gpio_num = pinA;
  configA.level_gpio_num = pinB;
  if (pcnt_new_channel(unit_, &configA, &channelA) != ESP_OK) return false;

  pcnt_chan_config_t configB = {};
  configB.edge_gpio_num = pinB;
  configB.level_gpio_num = pinA;
  if (pcnt_new_channel(unit_, &configB, &channelB) != ESP_OK) return false;

  const auto increase = PCNT_CHANNEL_EDGE_ACTION_INCREASE;
  const auto decrease = PCNT_CHANNEL_EDGE_ACTION_DECREASE;
  pcnt_channel_set_edge_action(channelA, invert ? increase : decrease,
                               invert ? decrease : increase);
  pcnt_channel_set_level_action(channelA, PCNT_CHANNEL_LEVEL_ACTION_KEEP,
                                PCNT_CHANNEL_LEVEL_ACTION_INVERSE);
  pcnt_channel_set_edge_action(channelB, invert ? decrease : increase,
                               invert ? increase : decrease);
  pcnt_channel_set_level_action(channelB, PCNT_CHANNEL_LEVEL_ACTION_KEEP,
                                PCNT_CHANNEL_LEVEL_ACTION_INVERSE);

  pcnt_unit_add_watch_point(unit_, PCNT_LIMIT);
  pcnt_unit_add_watch_point(unit_, -PCNT_LIMIT);
  pcnt_event_callbacks_t callbacks = {};
  callbacks.on_reach = DriveEncoder::onReach;
  if (pcnt_unit_register_event_callbacks(unit_, &callbacks, this) != ESP_OK) return false;

  gpio_set_pull_mode(static_cast<gpio_num_t>(pinA), GPIO_PULLUP_ONLY);
  gpio_set_pull_mode(static_cast<gpio_num_t>(pinB), GPIO_PULLUP_ONLY);
  if (pcnt_unit_enable(unit_) != ESP_OK) return false;
  if (pcnt_unit_clear_count(unit_) != ESP_OK) return false;
  return pcnt_unit_start(unit_) == ESP_OK;
}

int64_t DriveEncoder::count() {
  int raw = 0;
  int64_t accumulated = 0;
  portENTER_CRITICAL(&mux_);
  accumulated = accumulated_;
  portEXIT_CRITICAL(&mux_);
  pcnt_unit_get_count(unit_, &raw);
  return accumulated + raw;
}

void DriveEncoder::zero() {
  pcnt_unit_stop(unit_);
  pcnt_unit_clear_count(unit_);
  portENTER_CRITICAL(&mux_);
  accumulated_ = 0;
  portEXIT_CRITICAL(&mux_);
  pcnt_unit_start(unit_);
}

