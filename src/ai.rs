//! AI integration: daimon client, hoosh inference
//!
//! Provides the AGNOS integration layer for the Kiran game engine,
//! registering as a daimon agent and routing LLM requests through hoosh.

use std::sync::OnceLock;
use std::time::Duration;

use anyhow::Context;
use serde::{Deserialize, Serialize};

pub use hoosh::HooshClient;
pub use hoosh::inference::{InferenceRequest, InferenceResponse, Message, Role};

// ---------------------------------------------------------------------------
// Config
// ---------------------------------------------------------------------------

/// Configuration for connecting to the AGNOS daimon.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DaimonConfig {
    /// Base URL for the daimon agent-runtime API.
    pub daimon_url: String,
    /// Base URL for the hoosh LLM gateway.
    pub hoosh_url: String,
    /// Agent name to register as.
    pub agent_name: String,
}

impl Default for DaimonConfig {
    fn default() -> Self {
        Self {
            daimon_url: "http://localhost:8090".into(),
            hoosh_url: "http://localhost:8088".into(),
            agent_name: "kiran".into(),
        }
    }
}

// ---------------------------------------------------------------------------
// Client
// ---------------------------------------------------------------------------

/// Time limit for a whole request to daimon.
const DAIMON_TIMEOUT: Duration = Duration::from_secs(10);

/// Client for interacting with the AGNOS daimon and hoosh services.
pub struct DaimonClient {
    config: DaimonConfig,
    hoosh: HooshClient,
    /// Created on first use. Reused, so that connections are too.
    http: OnceLock<reqwest::Client>,
    agent_id: Option<String>,
}

impl DaimonClient {
    /// Create a new client with the given configuration.
    pub fn new(config: DaimonConfig) -> Self {
        let hoosh = HooshClient::new(&config.hoosh_url);
        Self {
            config,
            hoosh,
            http: OnceLock::new(),
            agent_id: None,
        }
    }

    // Daimon registration still uses direct HTTP — hoosh is for inference only
    fn http(&self) -> anyhow::Result<&reqwest::Client> {
        if let Some(client) = self.http.get() {
            return Ok(client);
        }
        let client = reqwest::Client::builder()
            .timeout(DAIMON_TIMEOUT)
            .build()
            .context("cannot create HTTP client")?;
        Ok(self.http.get_or_init(|| client))
    }

    /// URL below `/v1/agents` of daimon. Escapes the segments: an agent ID comes
    /// from the network.
    fn agents_url(&self, segments: &[&str]) -> anyhow::Result<reqwest::Url> {
        // `Url` escapes everything else, but leaves these out.
        for segment in segments {
            anyhow::ensure!(
                !matches!(*segment, "." | "..") && !segment.contains(char::is_control),
                "invalid daimon agent ID {segment:?}"
            );
        }
        let base = &self.config.daimon_url;
        let mut url =
            reqwest::Url::parse(base).with_context(|| format!("invalid daimon URL {base:?}"))?;
        url.path_segments_mut()
            .map_err(|()| anyhow::anyhow!("daimon URL {base:?} cannot have a path"))?
            .pop_if_empty()
            .extend(["v1", "agents"])
            .extend(segments);
        Ok(url)
    }

    /// Register Kiran as an agent with daimon.
    ///
    /// Fails if daimon cannot be reached within 10 seconds, answers with an error
    /// status, or does not assign an ID.
    pub async fn register(&mut self) -> anyhow::Result<String> {
        let url = self.agents_url(&["register"])?;
        let body = serde_json::json!({
            "name": self.config.agent_name,
            "capabilities": ["game-engine", "scene-management", "rendering"],
            "version": env!("CARGO_PKG_VERSION"),
        });

        let resp = self.http()?.post(url).json(&body).send().await?;
        let data: serde_json::Value = resp.error_for_status()?.json().await?;
        let id = data["id"]
            .as_str()
            .filter(|id| !id.is_empty())
            .context("daimon did not return an agent ID")?
            .to_string();
        self.agent_id = Some(id.clone());
        tracing::info!(agent_id = %id, "registered with daimon");
        Ok(id)
    }

    /// Send a heartbeat to daimon.
    ///
    /// Fails if not registered, or if daimon does not accept it, for example because
    /// it was restarted and no longer knows the agent.
    pub async fn heartbeat(&self) -> anyhow::Result<()> {
        let Some(ref id) = self.agent_id else {
            anyhow::bail!("not registered");
        };
        let url = self.agents_url(&[id, "heartbeat"])?;
        self.http()?.post(url).send().await?.error_for_status()?;
        Ok(())
    }

    /// Request LLM inference through hoosh.
    pub async fn infer(&self, prompt: &str, model: Option<&str>) -> anyhow::Result<String> {
        let request = InferenceRequest {
            model: model.unwrap_or("default").to_string(),
            prompt: prompt.to_string(),
            ..Default::default()
        };
        let response = self.hoosh.infer(&request).await?;
        Ok(response.text)
    }

    /// Request LLM inference with full control over the request.
    pub async fn infer_full(
        &self,
        request: &InferenceRequest,
    ) -> anyhow::Result<InferenceResponse> {
        Ok(self.hoosh.infer(request).await?)
    }

    /// Access the underlying hoosh client.
    #[must_use]
    pub fn hoosh(&self) -> &HooshClient {
        &self.hoosh
    }

    /// The registered agent ID, if any.
    #[must_use]
    pub fn agent_id(&self) -> Option<&str> {
        self.agent_id.as_deref()
    }

    /// The underlying configuration.
    #[must_use]
    pub fn config(&self) -> &DaimonConfig {
        &self.config
    }
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn default_config() {
        let cfg = DaimonConfig::default();
        assert_eq!(cfg.daimon_url, "http://localhost:8090");
        assert_eq!(cfg.hoosh_url, "http://localhost:8088");
        assert_eq!(cfg.agent_name, "kiran");
    }

    #[test]
    fn client_not_registered() {
        let client = DaimonClient::new(DaimonConfig::default());
        assert!(client.agent_id().is_none());
    }

    #[test]
    fn client_hoosh_accessible() {
        let client = DaimonClient::new(DaimonConfig::default());
        let _ = client.hoosh();
    }

    #[test]
    fn inference_request_reexport() {
        let req = InferenceRequest {
            model: "test".into(),
            prompt: "hello".into(),
            ..Default::default()
        };
        assert_eq!(req.model, "test");
    }

    #[test]
    fn config_serde_roundtrip() {
        let cfg = DaimonConfig::default();
        let json = serde_json::to_string(&cfg).unwrap();
        let decoded: DaimonConfig = serde_json::from_str(&json).unwrap();
        assert_eq!(decoded.daimon_url, cfg.daimon_url);
    }

    /// Answer one request with a fixed response; returns the base URL and the
    /// request line that was received.
    fn answer_once(
        status: &'static str,
        body: &'static str,
    ) -> (String, std::thread::JoinHandle<String>) {
        use std::io::{BufRead, BufReader, Read, Write};

        let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
        let url = format!("http://{}/", listener.local_addr().unwrap());
        let server = std::thread::spawn(move || {
            let (stream, _) = listener.accept().unwrap();
            let mut reader = BufReader::new(stream);
            let mut request = String::new();
            reader.read_line(&mut request).unwrap();
            let mut length = 0;
            loop {
                let mut line = String::new();
                reader.read_line(&mut line).unwrap();
                let line = line.trim().to_lowercase();
                if line.is_empty() {
                    break;
                }
                if let Some(value) = line.strip_prefix("content-length:") {
                    length = value.trim().parse().unwrap();
                }
            }
            reader.read_exact(&mut vec![0; length]).unwrap();
            write!(
                reader.get_mut(),
                "HTTP/1.1 {status}\r\nContent-Type: application/json\r\n\
                 Content-Length: {}\r\nConnection: close\r\n\r\n{body}",
                body.len()
            )
            .unwrap();
            request.trim().to_owned()
        });
        (url, server)
    }

    fn client(daimon_url: String) -> DaimonClient {
        DaimonClient::new(DaimonConfig {
            daimon_url,
            ..Default::default()
        })
    }

    #[tokio::test]
    async fn register_stores_id() {
        let (url, server) = answer_once("200 OK", r#"{"id": "agent-1"}"#);
        let mut client = client(url);
        assert_eq!(client.register().await.unwrap(), "agent-1");
        assert_eq!(client.agent_id(), Some("agent-1"));
        assert_eq!(server.join().unwrap(), "POST /v1/agents/register HTTP/1.1");
    }

    #[tokio::test]
    async fn register_reports_failures() {
        for (status, body) in [
            ("500 Internal Server Error", r#"{"id": "agent-1"}"#),
            ("200 OK", r#"{"error": "full"}"#),
            ("200 OK", r#"{"id": ""}"#),
        ] {
            let (url, server) = answer_once(status, body);
            let mut client = client(url);
            assert!(client.register().await.is_err(), "{status} {body}");
            assert_eq!(client.agent_id(), None);
            server.join().unwrap();
        }
    }

    #[tokio::test]
    async fn heartbeat_escapes_id_and_reports_rejection() {
        let (url, server) = answer_once("404 Not Found", "{}");
        let mut client = client(url);
        client.agent_id = Some("a/../b?c".into());
        assert!(client.heartbeat().await.is_err());
        assert_eq!(
            server.join().unwrap(),
            "POST /v1/agents/a%2F..%2Fb%3Fc/heartbeat HTTP/1.1"
        );
    }

    #[test]
    fn agent_id_cannot_leave_its_path() {
        let client = DaimonClient::new(DaimonConfig::default());
        for id in ["..", ".", "\t..", "a\nb"] {
            assert!(client.agents_url(&[id, "heartbeat"]).is_err(), "{id:?}");
        }
        let url = client.agents_url(&["a/../b", "heartbeat"]).unwrap();
        assert_eq!(url.path(), "/v1/agents/a%2F..%2Fb/heartbeat");
    }
}
