#property strict
#include <Trade/Trade.mqh>

CTrade trade;
string g_active_prediction_id = "";

// NOTE: Replace socket glue with production ZeroMQ bridge library in terminal deployment.

void CancelAllPending() {
  for(int i=OrdersTotal()-1; i>=0; i--) {
    ulong ticket = OrderGetTicket(i);
    if(ticket > 0) {
      trade.OrderDelete(ticket);
    }
  }
}

void SyncTradePlan(string prediction_id) {
  if(g_active_prediction_id != "" && g_active_prediction_id != prediction_id) {
    CancelAllPending();
  }
  g_active_prediction_id = prediction_id;
}

void OnTick() {
  // Production flow:
  // 1) Read latest TradePlan JSON from bridge
  // 2) Sync prediction id and pending order set
  // 3) Publish execution state packet back to Python
}
